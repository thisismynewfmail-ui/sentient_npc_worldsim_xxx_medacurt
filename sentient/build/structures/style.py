"""Cultural design languages (generation 3): how each people builds.

The palette (palettes.py) says which blocks a people builds with at each level of wealth; the design language says how
it puts them together - the massing it favours, its roofs (thatch hips, steep slate, kawara eaves turned up at the corners,
domes, flat roofs with parapets and roof terraces, glass towers), its window rhythm, the ornament on its fronts (half
timbering and flower boxes, porticos and columns, lattice screens and striped awnings, carved glyph bands and rune lamps,
neon blade signs and paper lanterns, battlements and braziers, scrap patchwork), its yards and courts, and how its
buildings age.  Technology moves every people's materials on continuously (glass, steel, LED, composite and honeycomb
glass as it rises) - there are no fixed ages.

  hearth    timber-framed cottages and halls: thatch and red tile, plaster in soft colours, flower boxes, porches, chimneys
  iron      brick and iron: terraces, tenements, mansards, water tanks, smokestacks, iron trim, gas lamps
  sun       adobe and sandstone round courts: flat roofs with parapets, domes, lattice screens, striped awnings, palms
  frost     log and dark plank longhouses: steep slate and shingle, carved ridge ends, banners, braziers
  verdant   jungle timber: hipped thatch, moss and vines, round huts, deep eaves, bamboo and planters
  aurelian  plaster, marble and terracotta: porticos and pediments, colonnades, courtyards, statues, domes on the great halls
  meridian  concrete, glass and steel: setbacks, podium towers, roof terraces and gardens, canopies, neon in the rich streets
  ashen     scrap and rusted iron: patchwork walls, tin sheds, barricades, braziers
  stone     granite, basalt and deepslate: battlements, round towers, buttresses, braziers, gold in the great halls
  neo       machiya and neon: kawara eaves, paper screens, lattice, noren, lanterns, neon blades, pagoda roofs
  elder     ancient brick, jade and gold: green-tiled eaves and domes, glyph bands, rune lamps, crystal finials, white spires
"""
import random

from ...world import blocks as B
from . import features as F

b = B.bid
N_, E_, S_, W_ = 0, 1, 2, 3
NEIGH = ((0, -1), (1, 0), (0, 1), (-1, 0))

# massing preferences per culture and role: kinds tried first (the archetype's own list is filtered/reordered by these)
MASSING = {
    "hearth":   {"home": ["L", "xgable", "T", "Tb", "U", "rect"], "shop": ["xgable", "L", "Tb", "rect"],
                 "civic": ["tower", "T", "cross", "U", "L", "aisled"], "temple": ["aisled", "cross", "tower", "Tb"],
                 "craft": ["L", "Tb", "xgable", "rect"], "industry": ["rect", "L", "aisled"], "tower": ["podium", "setback"]},
    "iron":     {"home": ["xgable", "rect", "L", "Tb"], "shop": ["rect", "chamfer", "Tb", "L"], "civic": ["T", "tower", "U", "court", "aisled"],
                 "temple": ["tower", "aisled", "cross"], "craft": ["Tb", "rect", "L"], "industry": ["aisled", "rect", "Tb", "L"],
                 "tower": ["setback", "podium"]},
    "sun":      {"home": ["court", "U", "L", "chamfer", "rect"], "shop": ["L", "chamfer", "U", "rect"], "civic": ["court", "cross", "T", "octagon"],
                 "temple": ["cross", "octagon", "court", "round"], "craft": ["L", "U", "rect"], "industry": ["U", "rect"],
                 "tower": ["setback", "podium"]},
    "frost":    {"home": ["rect", "Tb", "L", "xgable"], "shop": ["Tb", "rect", "xgable"], "civic": ["Tb", "T", "cross", "tower", "aisled"],
                 "temple": ["aisled", "Tb", "cross", "tower"], "craft": ["rect", "L", "Tb"], "industry": ["rect", "Tb"],
                 "tower": ["setback", "podium"]},
    "verdant":  {"home": ["octagon", "round", "L", "chamfer", "rect"], "shop": ["chamfer", "octagon", "L", "rect"],
                 "civic": ["round", "cross", "octagon", "T"], "temple": ["round", "octagon", "cross"], "craft": ["L", "octagon", "rect"],
                 "industry": ["rect", "L"], "tower": ["setback", "podium"]},
    "aurelian": {"home": ["court", "U", "T", "L", "rect"], "shop": ["L", "T", "chamfer", "rect"], "civic": ["T", "court", "cross", "U", "aisled"],
                 "temple": ["T", "aisled", "cross", "round"], "craft": ["L", "U", "rect"], "industry": ["rect", "U"],
                 "tower": ["podium", "setback"]},
    "meridian": {"home": ["L", "chamfer", "setback", "T", "rect"], "shop": ["chamfer", "L", "rect"], "civic": ["setback", "T", "L", "U", "chamfer"],
                 "temple": ["octagon", "T", "round"], "craft": ["rect", "L", "chamfer"], "industry": ["rect", "L", "Tb"],
                 "tower": ["podium", "setback"]},
    "ashen":    {"home": ["L", "rect", "chamfer"], "shop": ["L", "rect"], "civic": ["L", "tower", "rect"], "temple": ["rect", "tower"],
                 "craft": ["L", "rect"], "industry": ["rect", "L"], "tower": ["podium", "setback"]},
    "stone":    {"home": ["L", "court", "rect", "Tb"], "shop": ["rect", "L", "Tb"], "civic": ["court", "tower", "octagon", "cross"],
                 "temple": ["octagon", "cross", "tower", "aisled"], "craft": ["L", "rect"], "industry": ["rect", "L"],
                 "tower": ["setback", "podium"]},
    "neo":      {"home": ["rect", "L", "Tb", "xgable"], "shop": ["rect", "Tb", "L"], "civic": ["L", "T", "U", "setback"],
                 "temple": ["T", "cross", "rect"], "craft": ["rect", "Tb"], "industry": ["rect", "L"], "tower": ["podium", "setback"]},
    "elder":    {"home": ["court", "octagon", "L", "T", "chamfer"], "shop": ["chamfer", "octagon", "L", "rect"],
                 "civic": ["cross", "octagon", "court", "round"], "temple": ["round", "octagon", "cross"], "craft": ["L", "chamfer", "octagon"],
                 "industry": ["rect", "L"], "tower": ["setback", "podium"]},
}

# roof forms per culture and role (wealth may lift or change them; tech flattens the modern ones)
ROOFS = {
    "hearth":   {"home": "gable", "shop": "gable", "civic": "hip", "temple": "steep", "craft": "gable", "industry": "gable", "tower": "flat"},
    "iron":     {"home": "gable", "shop": "mansard", "civic": "mansard", "temple": "steep", "craft": "gable", "industry": "gable", "tower": "flat"},
    "sun":      {"home": "flat", "shop": "flat", "civic": "dome", "temple": "dome", "craft": "flat", "industry": "flat", "tower": "flat"},
    "frost":    {"home": "steep", "shop": "steep", "civic": "steep", "temple": "steep", "craft": "steep", "industry": "steep", "tower": "flat"},
    "verdant":  {"home": "hip", "shop": "hip", "civic": "hip", "temple": "hip", "craft": "hip", "industry": "hip", "tower": "flat"},
    "aurelian": {"home": "hip", "shop": "hip", "civic": "hip", "temple": "gable", "craft": "hip", "industry": "gable", "tower": "flat"},
    "meridian": {"home": "flat", "shop": "flat", "civic": "flat", "temple": "flat", "craft": "flat", "industry": "flat", "tower": "flat"},
    "ashen":    {"home": "shed", "shop": "shed", "civic": "flat", "temple": "flat", "craft": "shed", "industry": "flat", "tower": "flat"},
    "stone":    {"home": "steep", "shop": "steep", "civic": "flat", "temple": "steep", "craft": "steep", "industry": "flat", "tower": "flat"},
    "neo":      {"home": "eave", "shop": "eave", "civic": "eave", "temple": "eave", "craft": "gable", "industry": "flat", "tower": "flat"},
    "elder":    {"home": "eave", "shop": "hip", "civic": "dome", "temple": "dome", "craft": "hip", "industry": "hip", "tower": "flat"},
}
OVERHANG = {"hearth": 1, "iron": 0, "sun": 0, "frost": 1, "verdant": 1, "aurelian": 1, "meridian": 0, "ashen": 0, "stone": 0,
            "neo": 1, "elder": 1}
PARAPET = {"sun", "meridian", "stone", "ashen", "iron", "aurelian", "elder", "neo"}
BANNER = {"hearth": "red", "iron": "black", "sun": "gold", "frost": "black", "verdant": "green", "aurelian": "red",
          "meridian": "blue", "ashen": "black", "stone": "gold", "neo": "red", "elder": "blue"}
# the facade ornament every building of a people gets (by role); archetypes add their own
FACADE = {
    "hearth":   {"home": ["flower_boxes", "lamps", "chimney"], "shop": ["sign", "awning", "lamps", "flower_boxes"],
                 "civic": ["sign", "lamps", "banners"], "temple": ["bell"], "craft": ["sign", "lamps", "chimney"]},
    "iron":     {"home": ["lamps", "chimney"], "shop": ["sign", "awning", "lamps"], "civic": ["sign", "lamps", "clock"],
                 "temple": ["bell"], "craft": ["sign", "lamps", "chimney"], "industry": ["smokestack", "skylights"]},
    "sun":      {"home": ["lamps"], "shop": ["sign", "awning", "lamps"], "civic": ["sign", "colonnade", "banners"],
                 "temple": ["banners"], "craft": ["sign", "awning"]},
    "frost":    {"home": ["lamps", "chimney"], "shop": ["sign", "lamps"], "civic": ["sign", "banners", "lamps"],
                 "temple": ["banners"], "craft": ["sign", "lamps", "chimney"]},
    "verdant":  {"home": ["flower_boxes", "lamps"], "shop": ["sign", "lamps", "flower_boxes"], "civic": ["sign", "lamps", "banners"],
                 "temple": ["lamps"], "craft": ["sign", "lamps"]},
    "aurelian": {"home": ["lamps", "flower_boxes"], "shop": ["sign", "awning", "lamps"], "civic": ["sign", "portico", "banners"],
                 "temple": ["portico"], "craft": ["sign", "lamps"]},
    "meridian": {"home": ["lamps"], "shop": ["sign", "awning", "lamps"], "civic": ["sign", "lamps", "banners"],
                 "temple": ["lamps"], "craft": ["sign", "lamps"]},
    "ashen":    {"home": [], "shop": ["sign"], "civic": ["sign", "banners"], "temple": [], "craft": ["sign"]},
    "stone":    {"home": ["lamps", "chimney"], "shop": ["sign", "lamps"], "civic": ["sign", "banners", "lamps", "crenellation"],
                 "temple": ["buttresses", "banners"], "craft": ["sign", "lamps", "chimney"]},
    "neo":      {"home": ["paper_lanterns"], "shop": ["sign", "noren", "paper_lanterns", "kawara_canopy"],
                 "civic": ["sign", "paper_lanterns", "banners"], "temple": ["paper_lanterns"], "craft": ["sign", "noren"]},
    "elder":    {"home": ["rune_lamps"], "shop": ["sign", "rune_lamps"], "civic": ["sign", "rune_lamps", "glyph_band"],
                 "temple": ["rune_lamps", "glyph_band"], "craft": ["sign", "rune_lamps"]},
}
COURT_GROUND = {"hearth": "grass", "iron": "cobble_road", "sun": "mosaic_tiles", "frost": "gravel", "verdant": "moss_block",
                "aurelian": "mosaic_tiles", "meridian": "terrazzo", "ashen": "gravel", "stone": "cobblestone", "neo": "gravel",
                "elder": "ancient_tiles"}
YARD = {"hearth": "grass", "iron": "gravel", "sun": "sand", "frost": "gravel", "verdant": "grass", "aurelian": "grass",
        "meridian": "grass", "ashen": "ash", "stone": "cobblestone", "neo": "gravel", "elder": "ancient_tiles"}
# what wears into what in a rundown street
WEATHER = {
    "stone_bricks": ["cracked_stone_bricks", "mossy_stone_bricks"], "cobblestone": ["mossy_cobblestone"],
    "bricks": ["dirty_bricks"], "bricks_white": ["dirty_bricks", "bricks"], "bricks_brown": ["dirty_bricks"],
    "plaster_white": ["plaster_dirty"], "plaster_cream": ["plaster_dirty"], "plaster_ochre": ["plaster_dirty"],
    "plaster_rose": ["plaster_dirty"], "plaster_sky": ["plaster_dirty"], "plaster_sage": ["plaster_dirty"],
    "concrete_white": ["concrete_stained"], "concrete_gray": ["concrete_stained"], "concrete_beige": ["concrete_stained"],
    "iron_block": ["rusted_iron"], "metal_plate": ["rusted_iron"], "metal_cladding": ["rusted_iron"],
    "planks_oak": ["planks_dark", "planks_pine"], "planks_birch": ["planks_oak"], "planks_jungle": ["planks_dark"],
    "ancient_bricks": ["ancient_bricks_cracked", "ancient_bricks_mossy"], "sandstone_bricks": ["sandstone"],
    "limestone_bricks": ["limestone"], "white_composite": ["concrete_stained"], "facade_panel": ["concrete_stained"],
    "adobe": ["coarse_dirt"], "timber_frame": ["planks_dark"],
}


class Style:
    def __init__(self, culture):
        self.c = culture if culture in MASSING else "hearth"

    # ------------------------------------------------------------------------------------------------ palette
    def adapt_palette(self, eng):
        """Generation-3 finishes on top of the palette: the archetype's role, the people's own materials, and the
        materials technology brings, continuously (never by age)."""
        p, c, t, tier, role = eng.p, self.c, eng.tech, eng.tier, eng.arch.role
        if role in ("civic", "temple") and tier >= 2:
            if c in ("hearth", "aurelian", "iron") and p["wall"] in B.PLASTER.values():
                p["wall2"] = p.get("wall2") or p["wall"]
                p["wall"] = b("limestone_bricks") if c != "iron" else b("bricks")
            if c == "stone":
                p["wall"] = b("basalt_bricks") if tier >= 3 else b("stone_bricks")
            p["trim"] = p.get("trim") or (b("limestone_bricks") if c not in ("neo", "elder", "ashen") else p.get("trim"))
        if role == "industry":
            if c in ("hearth", "aurelian", "iron", "meridian", "frost", "stone"):
                p["wall"] = b("bricks") if t < 0.72 else b("metal_cladding")
                p["wall2"] = None
            p["window"] = b("glass") if t > 0.45 else (p["window"] or b("window_frame"))
            p["floor"] = b("stone_bricks") if t < 0.6 else B.CONCRETE["gray"]
        if c == "iron" and role == "home" and tier in (1, 2):
            p["wall"] = [b("bricks"), b("bricks_brown"), b("bricks"), b("bricks_white")][eng.spec.get("variant", 0) % 4]
        if c == "aurelian" and role in ("home", "shop") and tier >= 1:
            p["trim"] = p.get("trim") or b("limestone_bricks")
        if c == "sun" and tier >= 2 and role in ("home", "shop") and t > 0.2:
            p["window"] = b("lattice_window") if (eng.spec.get("variant", 0) % 2) else p["window"]
        if c == "neo" and tier <= 2 and role in ("shop", "home") and eng.spec.get("variant", 0) % 3 == 0:
            p["window"] = b("lattice_window")
        if role == "tower":
            # high-rise construction: a frame clad in each people's own modern material
            clad = {"meridian": b("glass_tinted") if tier >= 3 else b("white_composite"), "neo": b("facade_panel"),
                    "elder": b("white_composite"), "iron": b("bricks_brown") if t < 0.85 else b("metal_cladding"),
                    "aurelian": b("limestone_bricks"), "sun": b("sandstone_bricks"), "hearth": b("limestone_bricks"),
                    "frost": b("basalt_bricks"), "stone": b("basalt_bricks"), "verdant": b("white_composite"),
                    "ashen": b("metal_plate")}.get(c, b("concrete_white"))
            p["wall"] = clad
            p["wall2"] = None
            p["corner"] = b("steel_beam") if c not in ("aurelian", "sun", "elder", "hearth") else (b("jade_block") if c == "elder" else p.get("trim") or b("limestone_bricks"))
            p["trim"] = {"neo": B.CONCRETE["dark"], "elder": b("jade_block"), "iron": b("brass_block") if tier >= 3 else b("stone_bricks"),
                         "meridian": B.CONCRETE["dark"], "sun": b("terracotta"), "aurelian": b("marble"), "verdant": b("moss_block"),
                         "ashen": b("rusted_iron")}.get(c, b("stone_bricks"))
            p["window"] = b("glass_tinted") if c in ("meridian", "neo") else (b("glass_teal") if t > 0.8 else b("glass"))
            p["floor"] = b("terrazzo") if tier < 3 else b("marble_tiles")
            p["ceil"] = B.CONCRETE["gray"]
            p["light_in"] = b("led_panel") if t > 0.75 else b("lamp_block")
            p["door"] = B.DOOR["glass"]
        # technology, continuously
        if t > 0.86 and c in ("meridian", "elder", "aurelian", "hearth", "iron", "sun", "frost", "stone", "verdant") and tier >= 2:
            if c == "elder":
                p["wall"] = b("white_composite") if role in ("civic", "tower", "temple") or tier >= 3 else p["wall"]
                p["wall2"] = b("jade_block")
                p["window"] = b("hex_glass") if tier >= 3 else b("glass_teal")
            elif c == "meridian":
                p["wall"] = b("white_composite") if tier < 4 else b("glass_tinted")
                p["window"] = b("hex_glass") if role == "tower" and tier >= 3 else b("glass_tinted")
            elif role in ("civic", "tower", "shop"):
                p["wall2"] = b("white_composite")
                p["window"] = b("glass_teal") if tier >= 3 else p["window"]
            p["light_in"] = b("led_panel")
        if t > 0.94 and role in ("tower", "civic") and tier >= 3 and c not in ("ashen", "neo"):
            p["window"] = b("hex_glass")
        if c == "meridian" and t > 0.7 and role == "tower":
            p["window"] = p["window"] if p["window"] in (b("hex_glass"), b("glass_tinted")) else b("glass_teal")
        if p.get("stairs_in") is None:
            p["stairs_in"] = B.STAIRS["oak"]

    def wear_of(self, eng):
        """How worn a building is: poverty and the wasteland age buildings (rich streets keep theirs up)."""
        t = eng.tier
        base = {0: 0.55, 1: 0.25, 2: 0.06, 3: 0.0, 4: 0.0}[t]
        if self.c == "ashen":
            base = max(base, 0.45)
        if eng.spec.get("district") in ("slum",):
            base = max(base, 0.6)
        return base

    # ------------------------------------------------------------------------------------------------ massing, windows
    def massing_order(self, eng, rng):
        arch = eng.arch
        pref = MASSING[self.c].get(arch.role, MASSING[self.c].get("home"))
        own = list(arch.massing)
        if arch.role == "tower" or "fixed_massing" in arch.tags:
            ranked = list(own)
        else:
            ranked = [k for k in pref if k in own] + [k for k in own if k not in pref]
        # some variety: the second choice now and then, and never always the same shape on one street
        if arch.role != "tower" and "fixed_massing" not in arch.tags:
            if len(ranked) > 1 and rng.random() < 0.35:
                ranked[0], ranked[1] = ranked[1], ranked[0]
            if len(ranked) > 2 and rng.random() < 0.15:
                ranked[0], ranked[2] = ranked[2], ranked[0]
        elif len(ranked) > 1 and rng.random() < 0.2:
            ranked[0], ranked[1] = ranked[1], ranked[0]
        return ranked + ["rect"]

    def window_style(self, eng):
        p = eng.p
        role = eng.arch.role
        if role in ("civic", "temple") and eng.tier >= 2:
            return "tall"
        if self.c == "meridian" and eng.tier >= 2:
            return "band"
        if role in ("tower",) and eng.tech > 0.6:
            return "band"
        if role == "industry":
            return "tall" if eng.tech > 0.4 else "pairs"
        return p.get("win_style") or "pairs"

    def tower_wall(self, eng):
        if self.c in ("hearth", "aurelian", "frost") and eng.tier >= 1:
            return b("stone_bricks") if self.c != "aurelian" else b("limestone_bricks")
        return None

    def partition(self, eng):
        p = eng.p
        if self.c == "neo" and eng.tier <= 2:
            return b("paper_screen") if eng.arch.role == "home" else B.PLANKS["dark"]
        if eng.tech > 0.7:
            return B.CONCRETE["white"] if eng.tier >= 1 else B.CONCRETE["gray"]
        return p["wall"] if eng.tier >= 2 else (p.get("wall2") or p["wall"])

    # ------------------------------------------------------------------------------------------------ roofs
    def roof_kind(self, eng, wg):
        role = eng.arch.role
        tags = eng.arch.tags
        if wg.roof:
            return wg.roof
        if "pagoda" in tags:
            return "eave"
        if "fortified" in tags and self.c in ("sun", "stone", "ashen", "aurelian", "elder", "iron", "meridian"):
            return "flat"
        if "dome" in tags and wg.core and wg.width >= 9 and wg.depth >= 9 and self.c not in ("neo", "frost", "ashen"):
            return "dome"
        if "tower" in wg.tags:
            if self.c in ("hearth", "frost", "iron", "aurelian") and wg.width <= 9:
                return "spire"
            if self.c in ("elder", "sun") and wg.width <= 9:
                return "dome"
            return "flat"
        if "tier" in wg.tags or "podium" in wg.tags:
            return "flat"
        if "round" in wg.tags:
            return "dome" if (self.c in ("sun", "elder", "aurelian") or role in ("civic", "temple")) and eng.tier >= 2 else "cone"
        k = ROOFS[self.c].get(role, ROOFS[self.c]["home"])
        if k == "dome":
            k = "dome" if (wg.core and eng.tier >= 2 and wg.width >= 9) else ("flat" if self.c == "sun" else "hip")
        if eng.tech > 0.82 and self.c not in ("neo", "elder", "frost", "verdant", "ashen") and role not in ("temple",):
            k = "flat"
        if self.c == "hearth" and eng.tier >= 3 and k == "gable":
            k = "hip"
        if self.c == "neo" and eng.tier >= 3 and role in ("shop", "home", "craft"):
            k = "flat"
        if self.c == "aurelian" and role == "temple":
            k = "gable"
        if k == "gable" and not wg.core and wg.width < wg.depth:
            k = "gable"
        return k

    def steep(self, eng):
        return self.c in ("frost", "stone") and eng.arch.role not in ("tower", "industry")

    def overhang(self, eng):
        return OVERHANG[self.c]

    def dome_ok(self, eng, wg):
        return wg.width >= 7 and wg.depth >= 7

    def dome_mat(self, eng):
        if self.c == "elder":
            return b("jade_block") if eng.tier < 4 else b("gold_block")
        if self.c == "sun":
            return eng.p["roof"] if eng.p["roof"] not in (b("adobe"), b("sandstone")) else B.ROOF["blue"]
        if self.c == "aurelian":
            return b("roof_copper") if eng.tier >= 3 else B.ROOF["terracotta"]
        if eng.tech > 0.85:
            return b("hex_glass")
        return b("roof_copper")

    def finial(self, eng):
        if self.c == "elder":
            return b("rune_lamp")
        if eng.tier >= 3:
            return b("gold_block")
        return eng.p.get("trim") if eng.p.get("trim") and B.SHAPE[eng.p["trim"]] == "cube" else b("stone_bricks")

    def parapet(self, eng):
        if self.c not in PARAPET:
            return None
        t = eng.p.get("trim")
        if self.c == "sun":
            return b("terracotta") if eng.tier >= 2 and eng.arch.role in ("civic", "temple") else b("sandstone_bricks")
        if t in (b("gold_block"),) and eng.arch.role not in ("civic", "temple") or (t and B.LIGHT[t] > 0):
            t = None
        if t and B.SHAPE[t] == "cube" and B.OPAQUE[t]:
            return t
        return eng.p["wall"] if B.OPAQUE[eng.p["wall"]] else B.CONCRETE["white"]

    def terrace_rail(self, eng):
        return self.rail_block(eng)

    def rail_block(self, eng):
        if eng.tech > 0.72:
            return b("glass_railing")
        if self.c in ("iron", "meridian", "ashen"):
            return b("iron_bars")
        if self.c in ("aurelian", "sun", "stone", "elder"):
            return b("stone_wall")
        return B.FENCE["dark"] if self.c in ("neo", "frost") else B.FENCE["oak"]

    def slab_block(self, eng):
        if eng.tech > 0.8:
            return B.SLAB["composite"]
        if self.c in ("aurelian", "elder"):
            return B.SLAB["marble"]
        if self.c == "sun":
            return B.SLAB["sandstone"]
        if self.c in ("iron", "meridian", "stone"):
            return B.SLAB["stone"]
        return B.SLAB["oak"] if self.c not in ("neo", "frost") else B.SLAB["dark"]

    def roof_top(self, eng, flats, top, skip):
        F.rooftop(eng, flats, top, skip)

    def roof_details(self, eng, wings, top, surf, skip):
        """Ridge ornaments: carved ridge ends (frost), ridge tiles (neo/elder), lightning rods (iron)."""
        if not surf:
            return
        bp = eng.bp
        peak = max(surf.values())
        if self.c == "frost" and eng.tier >= 1:
            for (x, z), y in surf.items():
                if y == peak and bp.get(x, y + 1, z) in (None, 0):
                    ends = [(x + dx, z + dz) for dx, dz in NEIGH if (x + dx, z + dz) not in surf]
                    if ends:
                        bp.set(x, y + 1, z, B.FENCE["dark"])
        if self.c == "iron" and eng.tier >= 2:
            pts = [c for c, y in surf.items() if y == peak]
            if pts:
                x, z = pts[len(pts) // 2]
                if bp.get(x, peak + 1, z) in (None, 0):
                    bp.set(x, peak + 1, z, b("iron_bars"))

    def garden_roof(self, eng):
        return (self.c in ("meridian", "elder", "verdant") and eng.tier >= 3) or (eng.tech > 0.85 and eng.tier >= 2)

    # ------------------------------------------------------------------------------------------------ ornament
    def shell_details(self, eng):
        """Plinth, quoins and floor bands on the walls before windows and doors go in."""
        bp, p = eng.bp, eng.p
        c, tier = self.c, eng.tier
        plinth = None
        if tier >= 2 and c in ("hearth", "aurelian", "iron", "elder", "stone", "frost"):
            plinth = p.get("found") if p.get("found") not in (b("dirt"), b("slag")) else None
        trim = p.get("trim")
        for wg in eng.wings:
            per = wg.perimeter()
            for c_ in per:
                outs = [f for f, (dx, dz) in enumerate(NEIGH) if eng.outside_at((c_[0] + dx, c_[1] + dz), eng.base + 1)]
                if not outs:
                    continue
                if plinth and wg.lift == 0:
                    v = bp.get(c_[0], eng.base + 1, c_[1])
                    if v and B.SHAPE[v] == "cube" and B.OPAQUE[v] and v != b("ladder"):
                        bp.set(c_[0], eng.base + 1, c_[1], plinth)
            if trim and B.SHAPE[trim] == "cube":
                for k in range(wg.lift + 1, wg.lift + wg.floors):
                    y = eng.slab_y(wg, k)
                    for c_ in per:
                        if any(eng.outside_at((c_[0] + dx, c_[1] + dz), y) for dx, dz in NEIGH):
                            bp.set(c_[0], y, c_[1], trim)
            corner = p.get("corner")
            if corner and B.SHAPE[corner] == "cube":
                for c_ in per:
                    outs = [f for f, (dx, dz) in enumerate(NEIGH) if eng.outside_at((c_[0] + dx, c_[1] + dz), eng.base + 2)]
                    if len(outs) >= 2:
                        for y in range(eng.slab_y(wg, wg.lift) + 1, wg.top(eng.base)):
                            v = bp.get(c_[0], y, c_[1])
                            if v and B.SHAPE[v] == "cube" and v != b("ladder"):
                                bp.set(c_[0], y, c_[1], corner)
        if self.c == "hearth" and p.get("wall2") in (b("timber_frame"), b("timber_cross")):
            F.timber(eng)

    def facade(self, eng):
        role = eng.arch.role if eng.arch.role in ("home", "shop", "civic", "temple", "craft", "industry") else "civic"
        feats = list(FACADE[self.c].get(role, []))
        if "fortified" in eng.arch.tags and self.c in ("sun", "stone", "ashen", "aurelian", "elder", "iron", "meridian"):
            feats.append("crenellation")
        if eng.arch.role == "tower":
            feats.append("crown")
        if eng.arch.store and "sign" not in feats and eng.arch.public:
            feats.insert(0, "sign")
        if self.c in ("neo", "meridian") and role in ("shop", "craft") and (eng.tier >= 2 or eng.tech > 0.72):
            feats.append("neon_blade")
        if self.c in ("hearth", "verdant", "frost") and role == "home" and eng.tier >= 1 and eng.rng.random() < 0.5:
            feats.append("porch")
        if self.c == "aurelian" and role == "home" and eng.tier >= 3:
            feats.append("portico")
        if self.c in ("meridian", "iron", "aurelian", "sun") and eng.floors >= 2 and eng.tier >= 2 and role in ("home", "shop"):
            feats.append("balconies")
        # the structural fronts first (they need the clear yard), then what hangs on the walls
        first = ("portico", "porch", "colonnade", "balconies")
        feats = [f for f in feats if f in first] + [f for f in feats if f not in first]
        own = [f for f in eng.arch.features if f in first]
        for f in own:
            fn = F.FEATURES.get(f)
            if fn:
                fn(eng)
        for f in feats:
            if f in eng.arch.features:
                continue
            fn = F.FEATURES.get(f)
            if fn:
                fn(eng)
        eng.front_done = set(own)

    def feature(self, name):
        return F.FEATURES.get(name)

    def banner_block(self, eng):
        col = BANNER.get(self.c, "red")
        if col == "red":
            return b("banner")
        return B.BANNERS.get(col, b("banner"))

    def court_ground(self, eng):
        return b(COURT_GROUND.get(self.c, "grass"))

    def court_plants(self, eng):
        if self.c in ("sun",):
            return [b("potted_plant"), b("planter")]
        if self.c in ("neo",):
            return [b("bamboo"), b("potted_plant")]
        return [b("potted_plant"), b("planter") if eng.tech > 0.5 else b("potted_plant")]

    # ------------------------------------------------------------------------------------------------ yard
    def yard(self, eng):
        """The parts of the lot the building leaves open: ground, plants, a path round to the back; the court."""
        bp = eng.bp
        if getattr(eng, "court_cells", None):
            F.court_garden(eng)
        foot = eng.allcells
        ground = b(YARD.get(self.c, "grass"))
        rng = random.Random(eng.spec.get("seed", 0) * 31 + 7)
        court = set(getattr(eng, "court_cells", None) or ())
        for x in range(eng.w):
            for z in range(eng.d):
                if (x, z) in foot or (x, z) in court:
                    continue
                if bp.get(x, 0, z) in (None,):
                    bp.set(x, 0, z, ground if eng.tier >= 1 or self.c in ("ashen", "neo", "elder", "stone") else b("coarse_dirt"))
                if bp.get(x, 1, z) not in (None, 0):
                    continue
                near_wall = any((x + dx, z + dz) in foot for dx, dz in NEIGH)
                r = rng.random()
                if self.c in ("hearth", "verdant", "aurelian", "meridian", "elder") and eng.tier >= 1:
                    if near_wall and r < 0.18:
                        bp.set(x, 1, z, b("potted_plant") if self.c != "verdant" else b("berry_bush"))
                    elif not near_wall and r < 0.07 and eng.tier >= 2:
                        bp.set(x, 1, z, B.LEAVES["dark"] if self.c != "elder" else B.LEAVES["willow"])
                elif self.c == "sun" and r < 0.05 and not near_wall:
                    bp.set(x, 1, z, b("potted_plant"))
                elif self.c == "neo" and r < 0.08 and not near_wall:
                    bp.set(x, 1, z, b("bamboo"))
                elif self.c in ("ashen", "iron") and r < 0.08:
                    bp.set(x, 1, z, b("barrel") if r < 0.04 else b("crate"))
                elif self.c == "stone" and r < 0.05 and not near_wall:
                    bp.set(x, 1, z, b("mossy_cobblestone") if r < 0.025 else b("cobblestone"))
                elif self.c == "frost" and r < 0.05 and not near_wall:
                    bp.set(x, 1, z, b("hay_bale") if eng.arch.role == "home" else b("barrel"))

    # ------------------------------------------------------------------------------------------------ wear
    def weather(self, eng):
        """Rundown buildings: stone cracks and grows moss, plaster stains, brick blackens, iron rusts, a window or two
        is boarded up - never a hole in a wall or a roof."""
        bp = eng.bp
        rng = random.Random(eng.spec.get("seed", 0) * 7 + 3)
        wear = eng.wear
        names = {}
        for (x, y, z), v in list(bp.blocks.items()):
            bid = v[0]
            if not bid or y < 1:
                continue
            nm = names.get(bid)
            if nm is None:
                nm = names[bid] = B.BLOCKS[bid]["name"]
            if nm in WEATHER and rng.random() < wear * 0.45:
                exposed = any(bp.get(x + dx, y, z + dz) in (None, 0) and (x + dx, z + dz) not in eng.allcells
                              for dx, dz in NEIGH)
                if exposed:
                    to = rng.choice(WEATHER[nm])
                    bp.setp(x, y, z, b(to), v[1], v[2])
            elif B.BLOCKS[bid]["tags"] and "glass" in B.BLOCKS[bid]["tags"] and B.SHAPE[bid] == "cube" and rng.random() < wear * 0.12:
                if any(bp.get(x + dx, y, z + dz) in (None, 0) and (x + dx, z + dz) not in eng.allcells for dx, dz in NEIGH):
                    bp.setp(x, y, z, B.PLANKS["dark"] if self.c != "ashen" else b("metal_plate"), 0, v[2])


_STYLES = {}


def style_for(culture):
    s = _STYLES.get(culture)
    if s is None:
        s = _STYLES[culture] = Style(culture)
    return s
