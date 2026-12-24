"""CITYBUILDING engine, generation 3: quarters, neighbourhoods and the cultural structure library.

The street grid, the blocks and their district types and wealth tiers are the generation-2 planner's (TownPlanner); on
top of that every block becomes a *quarter* with a character and a name of its own (the Old Market, Lantern Row, the
Brickside terraces, Noble Hill, the neon district, the financial district, the works, the farmland...), and every lot is
given an archetype of the structure library (sentient/build/structures) chosen by what the quarter is, what the town can
afford, its people and its technology:

  * homes by quarter and wealth: shanties and lean-tos in the slums, row houses, tenements and boarding houses in the
    workers' quarters, family houses, townhouses, bungalows, courtyard houses in the streets of the middling, villas,
    terraced residences and octagon houses in the garden suburbs, manors and palaces on Noble Hill - in poor streets they
    are built lower and wear (style.wear_of), in rich ones they are kept up and ornamented;
  * stores where their clientele lives (the generation-2 demand and district preferences), each store as the archetype
    variant that fits the town (an inn or a grand hotel, a general store or a supermarket, a tavern or a nightclub);
  * services placed where a town would put them: the guard station by the square and a second one by the edge of a
    big town, the fire watch on an avenue, the courthouse and the hall in the civic quarter, the prison and the
    observatory out on the edge, the railway station on the main road where it leaves the town, schools among the homes;
  * great buildings that take whole blocks: a capitol in a capital, great temples, academies, hospitals, office blocks
    and skyscrapers in a financial district, arcologies in the cities of the far future, factories, foundries and power
    stations in the works.

The plan stays a pure function of (seed, town record): worker processes regenerate it while generating chunks.
"""
import math
import random

from ..core.rng import hash64, clamp
from ..world import names as N
from .city_engine import TownPlanner, STORES, ERA_NO_STORES, FIELD_CROPS, N_, E_, S_, W_
from .structures import catalogue as CAT
from ..world.chunk import OLD_H as H        # (generation 3 builds under the sky worlds had then)

GEN3 = 3

# quarter -> words for its name ({a}: a place root of the culture, {s}: a family name)
QUARTER_NAMES = {
    "civic_square": ["{a} Square", "the Great Square", "Founders' Square"],
    "civic_center": ["the Civic Quarter", "{a} Court", "Hall Street"],
    "temple_quarter": ["the Temple Quarter", "{a} Close", "Pilgrims' Row"],
    "high_street": ["High Street", "{a} Street", "the Market Way"],
    "market_quarter": ["the Old Market", "{a} Market", "Traders' Row"],
    "neon_district": ["the Neon District", "{a} Lights", "Lantern Alley"],
    "financial": ["the Financial District", "{a} Exchange", "Tower Row"],
    "residential": ["{a} Lanes", "{s} Street", "{a} End"],
    "workers_quarter": ["{a}side", "the Terraces", "{s} Row"],
    "garden_suburb": ["{a} Gardens", "{a} Park", "Greenways"],
    "villa_quarter": ["{a} Heights", "the Villas", "{s} Rise"],
    "noble_hill": ["Noble Hill", "{a} Hill", "the High Town"],
    "slum": ["the Rookery", "{a} Shambles", "the Warrens"],
    "factory_district": ["the Works", "{a} Yards", "Smokestack Row"],
    "farmland": ["{a} Fields", "the Farmsteads", "{a} Meadows"],
}

# homes: quarter -> [(archetype, weight)]
HOMES = {
    "slum": [("shack", 4), ("hovel_row", 3), ("ashen_shelter", 2), ("ashen_bunker", 1), ("tenement", 1)],
    "workers_quarter": [("rowhouse", 3), ("cottage", 2), ("tenement", 2), ("dormitory_house", 1), ("round_house", 1),
                        ("longhouse", 1), ("hovel_row", 0.4), ("ashen_bunker", 1), ("apartment_block", 2)],
    "residential": [("family_house", 4), ("townhouse", 2), ("split_house", 2), ("bungalow", 2), ("cottage", 1), ("apartment_block", 1.5),
                    ("courtyard_house", 2), ("round_house", 1), ("octagon_house", 0.5), ("longhouse", 1), ("tower_house", 0.5),
                    ("sun_tower_house", 1.5), ("terrace_villa", 0.5), ("ashen_bunker", 2)],
    "garden_suburb": [("villa", 2), ("family_house", 2), ("bungalow", 2), ("courtyard_house", 2), ("octagon_house", 1),
                      ("terrace_villa", 1.5), ("split_house", 1), ("sun_tower_house", 1)],
    "villa_quarter": [("villa", 4), ("courtyard_house", 2), ("terrace_villa", 2), ("octagon_house", 1), ("townhouse", 1)],
    "noble_hill": [("manor", 4), ("noble_palace", 1), ("villa", 2), ("courtyard_house", 1)],
    "farmland": [("farmhouse", 5), ("cottage", 2), ("barn", 1), ("hearth_mill_house", 0.5), ("longhouse", 0.5)],
}
# store id -> archetype variants with a test of the town: (arch, weight, fn(planner) -> bool)
STORE_VARIANTS = {
    "general_store": [("general_store", 4, None), ("trading_post", 2, lambda p: p.size <= 1 or p.culture in ("frost", "verdant", "ashen")),
                      ("supermarket", 2, lambda p: p.size >= 3 and p.tech >= 0.55), ("neo_machiya_shop", 2, lambda p: p.culture == "neo"),
                      ("sun_bazaar", 1, lambda p: p.size >= 2 and p.culture in ("sun", "aurelian", "elder"))],
    "eatery": [("restaurant", 4, None), ("banquet_hall", 1, lambda p: p.size >= 3)],
    "tavern": [("tavern", 4, None), ("inn", 2, lambda p: p.size >= 2), ("hotel", 2, lambda p: p.size >= 3 and p.tech >= 0.45),
               ("nightclub", 1, lambda p: p.size >= 3 and p.tech >= 0.6), ("capsule_hotel", 1, lambda p: p.tech >= 0.7),
               ("neo_love_hotel", 1, lambda p: p.size >= 3), ("coach_station", 1, lambda p: p.size >= 2 and p.tech < 0.7)],
    "coffee_shop": [("cafe", 4, None), ("tea_house", 2, lambda p: p.culture in ("neo", "elder", "sun", "verdant"))],
    "boutique": [("boutique", 4, None), ("department_store", 1, lambda p: p.size >= 3 and p.tech >= 0.5)],
    "seed_store": [("seed_store", 3, None), ("greenhouse", 2, lambda p: p.tech >= 0.35)],
    "music_hall": [("theatre", 3, None), ("cinema", 2, lambda p: p.tech >= 0.6)],
    "barbershop": [("barbershop", 3, None), ("bathhouse", 2, lambda p: p.size >= 2)],
    "guardhouse": [("guard_station", 5, None), ("koban", 1, lambda p: p.tech >= 0.55)],
    "town_hall": [("town_hall", 5, None), ("elder_spire_hall", 3, None), ("aurelian_forum_hall", 2, lambda p: p.size >= 2)],
    "temple": [("temple", 4, None), ("chapel", 2, lambda p: p.size <= 1), ("pagoda_temple", 2, None), ("ziggurat_temple", 1, None),
               ("monastery", 3, lambda p: p.type == "monastery")],
    "builders_guild": [("builders_guild", 3, None), ("guildhall", 1, lambda p: p.size >= 2), ("frost_stave_hall", 2, None)],
    "machine_shop": [("machine_shop", 3, None), ("ashen_salvage_yard", 2, None), ("ashen_radio_shack", 1, None)],
    "pawnshop": [("pawnshop", 3, None), ("ashen_market", 2, None)],
    "brewery": [("brewery", 3, None), ("ashen_water_still", 2, None)],
    "gunsmith": [("gunsmith", 3, None), ("ashen_chop_shop", 2, None)],
    "masonry": [("masonry", 3, None), ("stone_deep_hall", 2, lambda p: p.size >= 2)],
    "florist": [("florist", 3, None), ("elder_crystal_garden", 2, None)],
    "library": [("library", 4, None), ("observatory", 1, lambda p: p.size >= 3 and p.tech >= 0.35)],
    "apothecary": [("apothecary", 4, None), ("research_lab", 1, lambda p: p.size >= 3 and p.tech >= 0.55)],
    "android_factory": [("android_body_shop", 1, None)], "android_recycler": [("android_breaker", 1, None)],
}
# services a town has beyond its stores: (arch, pref, needs(planner) -> count)
CIVIC = [
    ("fire_station", "avenue", lambda p: 1 if p.size >= 2 and p.tech >= 0.25 else 0),
    ("post_office", "commercial", lambda p: 1 if p.size >= 2 and p.tech >= 0.35 else 0),
    ("guard_station", "gate", lambda p: 1 if p.size >= 3 else 0),
    ("koban", "residential", lambda p: (2 if p.size >= 4 else 1) if p.tech >= 0.55 and p.culture in ("neo", "meridian", "elder") else 0),
    ("courthouse", "civic", lambda p: 1 if p.size >= 3 and p.tech >= 0.2 else 0),
    ("prison", "edge", lambda p: 1 if (p.size >= 3 or p.type == "fortress") and p.tech >= 0.2 else 0),
    ("training_hall", "residential", lambda p: 1 if p.size >= 2 else 0),
    ("observatory", "edge", lambda p: 1 if p.size >= 3 and p.tech >= 0.35 else 0),
    ("rail_station", "station", lambda p: 1 if p.size >= 2 and p.tech >= 0.7 else 0),
    ("research_lab", "civic", lambda p: 1 if p.size >= 3 and p.tech >= 0.6 else 0),
    ("data_center", "industrial", lambda p: 1 if p.size >= 3 and p.tech >= 0.85 else 0),
    ("embassy", "civic", lambda p: 1 if p.t.get("capital") and p.size >= 2 else 0),
    ("chapel", "residential", lambda p: 1 if p.size >= 2 else 0),
    ("sun_bazaar", "commercial", lambda p: 1 if p.size >= 2 and p.culture in ("sun",) else 0),
    ("frost_stave_hall", "civic", lambda p: 1 if p.size >= 2 and p.culture == "frost" else 0),
    ("verdant_canopy_hall", "civic", lambda p: 1 if p.size >= 2 and p.culture in ("verdant", "elder") else 0),
    ("neo_shrine_gate_hall", "civic", lambda p: 1 if p.size >= 1 and p.culture == "neo" else 0),
    ("stone_keep", "civic", lambda p: 1 if (p.type == "fortress" or (p.culture == "stone" and p.size >= 2)) else 0),
    ("ashen_scrap_fort", "civic", lambda p: 1 if p.culture == "ashen" and p.size >= 1 else 0),
    ("ashen_fight_pit", "commercial", lambda p: 1 if p.culture == "ashen" and p.size >= 2 else 0),
    ("iron_gasworks", "industrial", lambda p: 1 if p.culture in ("iron",) and p.size >= 2 and 0.5 <= p.tech <= 0.9 else 0),
    ("iron_rail_depot", "industrial", lambda p: 1 if p.culture in ("iron", "meridian") and p.size >= 3 and p.tech >= 0.5 else 0),
    ("hearth_mill_house", "outskirts", lambda p: 1 if p.type in ("farm", "village") and p.culture in ("hearth", "frost", "aurelian", "iron") else 0),
]
MEGASTRUCTURES = ("castle", "capitol", "stadium", "biodome", "sky_needle", "grand_arch")
# the blocks a megastructure takes of a town's share for them (a quarter of its blocks): a town is not all monuments - its
# people need homes, shops and workshops (the capitol, the seat of government, is never left out)
MEGA_COST = {"castle": 3, "stadium": 3, "biodome": 2, "sky_needle": 1, "grand_arch": 1, "capitol": 0}
SIZE_OF = {"hamlet": 0, "camp": 0, "village": 1, "farm": 1, "fishing": 1, "mining": 1, "monastery": 1, "fortress": 2, "ruins": 1,
           "town": 2, "industrial": 3, "city": 3, "metropolis": 4}


class TownPlanner3(TownPlanner):
    MEGAS, MEGA_COST, MEGA_SHARE = MEGASTRUCTURES, MEGA_COST, 4
    def __init__(self, town, seed):
        super().__init__(town, seed)
        # (generation 3 has random streams of its own: it never shares its plan with a generation-2 town)
        self.rng = random.Random(hash64(seed, "townplan3", town["id"]))
        self.arch_rng = random.Random(hash64(seed, "townarch3", town["id"]))
        self.size = SIZE_OF.get(self.type, 1)
        self.quarter_of = {}
        self.cat = {a.id: a for a in CAT.catalogue_for(self.culture, era=self.era)}

    # ------------------------------------------------------------------ results
    def result(self):
        res = super().result()
        res["gen"] = GEN3
        return res

    def plan(self):
        res = super().plan()
        # (the sky above the town: no tower, spire, needle or crown of a generation-3 town rises out of the world)
        room = max(12, H - 3 - int(self.y))
        qnames = {bl.get("id"): bl.get("qname") for bl in getattr(self, "blocks", None) or ()}
        for pl in res["plots"]:
            sp = pl.get("spec")
            if sp:
                sp["gen"] = GEN3
                sp["headroom"] = room
                if self.t.get("androids"):
                    sp["androids"] = self.t["androids"]     # (a town that has androids: their machines in its rooms, structures/rooms.py)
                    sp["cold"] = round(min(1.4, max(0.3, 1.45 - float(self.wealth) + (0.3 if self.culture == "ashen" else 0.0))), 2)      # (and what it does not ask about them)
            if pl.get("block") in qnames and qnames[pl["block"]]:
                pl["qname"] = qnames[pl["block"]]       # (the quarter's name: the map and the people know it)
        return res

    # ------------------------------------------------------------------ quarters
    def _assign_districts(self, blocks):
        super()._assign_districts(blocks)
        r = random.Random(hash64(self.seed, "quarters3", self.t["id"]))
        lex = N.CULTURES.get(self.culture, N.CULTURES["hearth"])
        used = set()
        for bl in blocks:
            q = self._quarter(bl)
            bl["quarter"] = q
            name = None
            for _ in range(6):
                pat = r.choice(QUARTER_NAMES.get(q, ["{a} Quarter"]))
                a = (r.choice(lex.get("place_a") or ["Old"]) + r.choice(lex.get("place_b") or ["ton"])).strip()
                s = (r.choice(lex.get("sur_a") or lex.get("sur") or ["Ash"]) + r.choice(lex.get("sur_b") or [""])).strip()
                name = pat.format(a=a, s=s)
                if name not in used:
                    break
            used.add(name)
            bl["qname"] = name
        for d in self.districts:
            bl = next((b_ for b_ in blocks if b_.get("id") == d["id"]), None)
            if bl is not None:
                d["quarter"] = bl["quarter"]
                d["name"] = bl["qname"]

    def _quarter(self, bl):
        dt, tier, d = bl.get("district"), bl.get("tier", 1), bl.get("d", 0.5)
        if dt == "plaza":
            return "civic_square"
        if dt == "civic":
            return "temple_quarter" if (bl.get("i", 0) + bl.get("j", 0)) % 3 == 0 else "civic_center"
        if dt == "commercial":
            if self.tech > 0.7 and self.type in ("city", "metropolis") and d < 0.42 and self.culture not in ("ashen", "verdant"):
                return "financial"
            if self.culture in ("neo", "meridian") and self.tech > 0.6 and self.size >= 2 and (bl.get("i", 0) * 7 + bl.get("j", 0)) % 3 == 1:
                return "neon_district"
            return "market_quarter" if d < 0.3 else "high_street"
        if dt == "residential":
            return {0: "workers_quarter", 1: "workers_quarter", 2: "residential", 3: "garden_suburb", 4: "villa_quarter"}[int(tier)]
        if dt == "slum":
            return "slum"
        if dt == "noble":
            return "noble_hill"
        if dt == "industrial":
            return "factory_district"
        if dt == "farm":
            return "farmland"
        return "residential"

    def _plot_quarter(self, pl):
        q = self.quarter_of.get(id(pl))
        if q:
            return q
        bid = pl.get("block")
        for bl in self.blocks:
            if bl.get("id") == bid:
                return bl.get("quarter", "residential")
        dt = pl.get("district")
        if dt == "farm":
            return "farmland"
        if dt in ("slum",):
            return "slum"
        return {0: "workers_quarter", 1: "workers_quarter", 2: "residential", 3: "garden_suburb", 4: "villa_quarter"}.get(pl.get("tier", 2), "residential")

    # ------------------------------------------------------------------ choosing archetypes
    def _ok(self, aid):
        a = self.cat.get(aid)
        return a is not None and a.in_tech(self.tech)

    def _pick(self, choices, fits=None):
        opts = []
        for item in choices:
            aid, wgt = item[0], item[1]
            test = item[2] if len(item) > 2 else None
            if not self._ok(aid):
                continue
            if test is not None and not test(self):
                continue
            if fits is not None and not fits(self.cat[aid]):
                continue
            opts.append((aid, wgt))
        if not opts:
            return None
        tot = sum(w for _, w in opts)
        x = self.arch_rng.random() * tot
        for aid, w in opts:
            x -= w
            if x <= 0:
                return self.cat[aid]
        return self.cat[opts[-1][0]]

    def _store_arch(self, store, fits=None):
        """The archetype a store is built as in this town (a variant that suits it, or the store's own)."""
        var = STORE_VARIANTS.get(store)
        if var:
            a = self._pick(var, fits)
            if a is not None:
                return a
        aid = CAT.STORE_ARCH.get(store)
        if aid and self._ok(aid) and (fits is None or fits(self.cat[aid])):
            return self.cat[aid]
        return CAT.ARCHETYPES.get(aid) if aid else None

    # ------------------------------------------------------------------ allocation
    def _allocate(self, blocks):
        rng = self.rng
        demand = self.demand()
        big, special = self._megas(blocks)
        center = [bl for bl in blocks if bl["district"] == "plaza"][0]
        small_town = self.type in ("village", "farm", "fishing", "mining", "fortress", "ruins", "monastery")
        free_blocks = [bl for bl in blocks if bl is not center]
        if small_town:
            center["district"] = "commercial"
            free_blocks = blocks
            special.insert(0, ("plaza", "center", {"stations": self._plaza_stalls()}))
        else:
            self._mega_block(center, "plaza", {"stations": self._plaza_stalls()})
        cap = int(len([bl for bl in free_blocks if not bl.get("mega")]) * 0.4)
        budget = max(1, len(blocks) // self.MEGA_SHARE)
        kept = []
        for item in big:
            if item[0] in self.MEGAS:
                c = self.MEGA_COST.get(item[0], 1)
                if c > budget:
                    continue
                budget -= c
            kept.append(item)
        big = kept
        merged = self._superblocks(blocks, big, center, small_town)
        if merged:
            free_blocks = [bl for bl in blocks if bl is not center or small_town]
        used = 0
        for (kind, pref, extra) in big:
            if used >= cap and kind not in self.MEGAS and kind not in ("android_factory", "android_recycler", "android_house"):
                break
            cands = [bl for bl in free_blocks if not bl.get("mega") and bl.get("reserved_for") in (None, kind)]
            mine = [bl for bl in cands if bl.get("reserved_for") == kind]
            if mine:
                cands = mine
            a = CAT.ARCHETYPES.get(kind)
            if a is not None:
                need = a.min_size
            else:
                need = {"market_hall": (13, 11), "apartment": (13, 12), "warehouse_big": (13, 10), "bank_hq": (17, 14)}.get(kind, (11, 11))
            if a is not None:
                # (the room _mega_block3 leaves an archetype: two off the width, a setback and one off the depth)
                pool = [bl for bl in cands if ((bl["x1"] - bl["x0"] + 1) - 2 >= need[0] and (bl["z1"] - bl["z0"] + 1) - 3 >= need[1])
                        or ((bl["z1"] - bl["z0"] + 1) - 2 >= need[0] and (bl["x1"] - bl["x0"] + 1) - 3 >= need[1])]
            else:
                pool = [bl for bl in cands if ((bl["x1"] - bl["x0"] + 1) >= need[0] + 2 and (bl["z1"] - bl["z0"] + 1) >= need[1] + 4)
                        or ((bl["x1"] - bl["x0"] + 1) >= need[1] + 4 and (bl["z1"] - bl["z0"] + 1) >= need[0] + 2)]
            if not pool:
                continue

            def score(bl, pref=pref):
                sc = 0.0
                q = bl.get("quarter")
                if bl["district"] == pref or q == pref:
                    sc -= 2.0
                if pref in ("civic", "commercial", "financial"):
                    sc += bl["d"] * 2
                elif pref == "industrial":
                    sc += 0 if bl["district"] == "industrial" else 1.5
                elif pref == "residential":
                    sc += 0 if bl["district"] in ("residential", "noble") else 1.0
                return sc + rng.random() * 0.4
            bl = min(pool, key=score)
            ok = self._mega_block3(bl, a, extra) if a is not None else self._mega_block(bl, kind, extra)
            if ok:
                used += len(bl.get("super") or (1,))       # (a merged block counts every block it was made of)
            if ok:
                if a is None:
                    sp = self.plots[-1].get("spec")
                    if sp:
                        sp["gen"] = GEN3
        plots = []
        for bl in free_blocks:
            if bl.get("mega"):
                continue
            plots += self._subdivide(bl)
        for pl in plots:
            self.quarter_of[id(pl)] = self._plot_quarter(pl)
        self._assign_specials(plots, special)
        self._assign_stores(plots, demand)
        self._assign_civic(plots)
        for pl in plots:
            if pl.get("assigned") or pl.get("merged"):
                continue
            self._assign_home(pl)
        for pl in plots:
            if pl.get("merged"):
                continue
            self._finalize_plot(pl)

    def demand(self):
        """The stores the town wants - and, in a town with androids, where they are mended and where they end: a body shop in a town
        with money, a breaker's yard in one without, and a yard in every modern city (a metropolis has the great one: _megas)."""
        want = super().demand()
        if not self.t.get("androids") or self.type in ("monastery", "ruins"):
            return want
        extra = []
        if self.size == 2 and self.tech >= 0.65 and self.wealth >= 0.5:
            extra.append("android_factory")
        if (self.size == 3 and self.tech >= 0.7) or (self.size in (2, 3) and self.wealth < 0.55):
            extra.append("android_recycler")
        at = min(len(want), 3)
        return want[:at] + extra + want[at:]

    def _megas(self, blocks):
        """Great buildings of a generation-3 town: archetypes of the library (or the generation-2 works that keep their
        builders: market halls of stalls, towers of flats, the bank headquarters)."""
        t, cult, tech = self.type, self.culture, self.tech
        big, special = super()._megas(blocks)
        out = []
        for (kind, pref, extra) in big:
            if kind in ("palace", "longhall"):
                out.append(("noble_palace", "civic", extra))
            elif kind == "cathedral":
                out.append(("great_temple", "civic", extra))
            elif kind == "factory":
                out.append(("factory" if not any(o[0] == "factory" for o in out) else
                            ("foundry" if cult in ("iron", "stone", "meridian", "hearth") else "factory"), "industrial", extra))
            elif kind == "office":
                if tech >= 0.72 and t == "metropolis" and not any(o[0] == "skyscraper" for o in out):
                    out.append(("skyscraper", "financial", extra))
                else:
                    out.append(("office_block", "financial", extra))
            elif kind == "hospital":
                out.append(("hospital", "civic", extra))
            elif kind == "barracks":
                out.append(("stone_keep" if cult in ("stone", "frost", "hearth", "aurelian", "iron") and t == "fortress" else
                            ("ashen_scrap_fort" if cult == "ashen" else "barracks"), "civic", extra))
            elif kind == "warehouse_big":
                out.append(("warehouse", "industrial", extra))
            elif kind == "market_hall" and cult in ("sun", "aurelian", "elder") and self._ok("sun_bazaar"):
                out.append(("sun_bazaar", "commercial", extra))
            elif kind == "apartment":
                # towers of flats of the library (a corridor and homes of their own on every floor)
                if self._ok("apartment_tower") and (t == "metropolis" or tech >= 0.75):
                    out.append(("apartment_tower", "residential", extra))
                elif self._ok("terrace_flats") and tech >= 0.8 and self.arch_rng.random() < 0.4:
                    out.append(("terrace_flats", "residential", extra))
                elif self._ok("apartment_block"):
                    out.append(("apartment_block", "residential", extra))
                else:
                    out.append((kind, pref, extra))
            else:
                out.append((kind, pref, extra))
        if self.t.get("capital") and self._ok("capitol"):
            out.insert(0, ("capitol", "civic", {}))
        if t in ("city", "metropolis") and self._ok("academy"):
            out.append(("academy", "civic", {}))
        if t == "metropolis" and self._ok("arcology") and tech >= 0.86:
            out.append(("arcology", "financial", {}))
        if t in ("city", "metropolis") and self._ok("mall") and tech >= 0.65:
            out.append(("mall", "commercial", {}))
        if t in ("industrial", "metropolis") and self._ok("power_station"):
            out.append(("power_station", "industrial", {}))
        if t == "metropolis" and tech >= 0.72 and self._ok("media_tower"):
            out.append(("media_tower", "financial", {}))
        if t in ("city", "metropolis") and tech >= 0.72 and self._ok("skyscraper") and not any(o[0] == "skyscraper" for o in out):
            out.append(("skyscraper", "financial", {}))
        # the megastructures: a castle over a fortress town or a capital of the old world, the stadium (or arena) of a city,
        # the biodome of a people who know glass and green, the arch of a capital, the needle over a metropolis's skyline
        cap = bool(self.t.get("capital"))
        if (t == "fortress" or (cap and t in ("town", "city", "fortress"))) and self._ok("castle"):
            out.insert(0, ("castle", "civic", {}))
        if t in ("city", "metropolis") and self._ok("stadium"):
            out.insert(1 if out and out[0][0] in ("castle", "capitol") else 0, ("stadium", "civic", {}))
        if t in ("city", "metropolis") and self._ok("biodome") and tech >= (0.62 if cult in ("elder", "verdant") else 0.8):
            out.append(("biodome", "civic", {}))
        if (cap or t == "metropolis") and self._ok("grand_arch"):
            out.append(("grand_arch", "civic", {}))
        if t == "metropolis" and self._ok("sky_needle"):
            out.append(("sky_needle", "financial", {}))
        # (the megastructures go first: a town is known by them; they do not count against the share of blocks the other
        #  great buildings may take)
        first = [o for o in out if o[0] in MEGASTRUCTURES]
        order = list(MEGASTRUCTURES)
        if cult in ("elder", "verdant") or (tech >= 0.9 and cult in ("meridian", "neo")):
            order.remove("biodome")
            order.insert(order.index("stadium"), "biodome")     # (the peoples of green and glass raise their dome first)
        first.sort(key=lambda o: order.index(o[0]))
        works = []
        if self.t.get("androids") and self.size >= 3 and tech >= 0.7:
            # every modern or future city makes androids and mends them (sentient/androids) - and a metropolis unmakes them on the same
            # scale; elsewhere there is a yard among the shops (demand)
            works = [("android_factory", "industrial", {})] + ([("android_recycler", "industrial", {})] if self.size >= 4 else [])
            if hash64(str(self.t.get("id")), str(self.t.get("name")), "house") % 100 < 36 + 60 * (1.0 - float(self.wealth)):
                works.append(("android_house", "industrial", {}))     # (it has no sign.  It has a chimney)
        out = first + works + [o for o in out if o[0] not in MEGASTRUCTURES]
        # (a world of one age keeps to it: no towers in the ancient world, no factories before machines)
        if self.era:
            no = ERA_NO_STORES.get(self.era, ())
            out = [o for o in out if not (o[0] in CAT.ARCHETYPES and CAT.ARCHETYPES[o[0]].store in no and o[0] not in ("hospital",))]
            if self.era in ("ancient", "medieval"):
                out = [o for o in out if o[0] not in ("skyscraper", "office_block", "arcology", "mall", "power_station", "media_tower",
                                                      "factory", "foundry", "hospital", "apartment", "bank_hq", "biodome", "sky_needle")]
        return out, special

    SUPER = {"stadium": 0.55, "castle": 0.0, "biodome": 0.45}

    def _superblocks(self, blocks, big, center, small_town):
        """Megastructures that need more ground than a block (a stadium's bowl, a castle's walls, a biodome) get blocks
        merged across the street between them - two, or four round a crossing - and the street there is closed.  Main
        avenues are never closed.  Returns the merged blocks (each reserved for its megastructure)."""
        xl, zl = getattr(self, "_xl", None), getattr(self, "_zl", None)
        out = []
        if not xl or not zl:
            return out
        for (kind, pref, extra) in big:
            if kind not in self.SUPER or not self._ok(kind):
                continue
            a = CAT.ARCHETYPES[kind]
            free = [bl for bl in blocks if not bl.get("mega") and not bl.get("reserved_for") and (bl is not center or small_town)]

            def fits(bw, bd, a=a):
                return any((bw if r_ in (N_, S_) else bd) - 2 >= a.min_size[0] and (bd if r_ in (N_, S_) else bw) - 3 >= a.min_size[1]
                           for r_ in (N_, E_))
            if any(fits(bl["x1"] - bl["x0"] + 1, bl["z1"] - bl["z0"] + 1) for bl in free):
                continue                                 # (a block of its own is big enough)
            idx = {(bl["i"], bl["j"]): bl for bl in free}
            best = None
            for bl in free:
                i, j = bl["i"], bl["j"]
                groups = [((i, j), (i + 1, j)), ((i, j), (i, j + 1)), ((i, j), (i + 1, j), (i, j + 1), (i + 1, j + 1))]
                for g in groups:
                    if any(k not in idx for k in g):
                        continue
                    lines = []
                    if any(k[0] == i + 1 for k in g):
                        lines.append(("x", xl[i + 1]))
                    if any(k[1] == j + 1 for k in g):
                        lines.append(("z", zl[j + 1]))
                    if any(ln[1][2] >= 3 for ln in lines):
                        continue                         # (never across a main avenue)
                    mem = [idx[k] for k in g]
                    x0, z0 = min(m["x0"] for m in mem), min(m["z0"] for m in mem)
                    x1, z1 = max(m["x1"] for m in mem), max(m["z1"] for m in mem)
                    if not fits(x1 - x0 + 1, z1 - z0 + 1):
                        continue
                    dd = math.hypot((x0 + x1) / 2.0 - self.cx, (z0 + z1) / 2.0 - self.cz) / max(1.0, float(self.R))
                    far = max(math.hypot(px - self.cx, pz - self.cz) for px in (x0, x1) for pz in (z0, z1)) / max(1.0, float(self.R))
                    if far > 1.12:
                        continue                         # (a megastructure stands on the town's levelled ground)
                    sc = len(g) * 0.6 + abs(dd - self.SUPER[kind]) * 2.0 + sum(ln[1][2] for ln in lines) * 0.4 + \
                        max(0.0, far - 0.9) * 6.0 + \
                        sum(1.0 for m in mem if m.get("district") == "industrial" and kind != "castle") + self.rng.random() * 0.2
                    if best is None or sc < best[0]:
                        best = (sc, g, mem, lines, (x0, z0, x1, z1), dd)
            if best is None:
                continue
            _, g, mem, lines, (x0, z0, x1, z1), dd = best
            # close the street(s) between them
            for (axis, ln) in lines:
                if axis == "x":
                    cells = [(x, z) for x in range(ln[0], ln[1] + 1) for z in range(z0, z1 + 1)]
                else:
                    cells = [(x, z) for z in range(ln[0], ln[1] + 1) for x in range(x0, x1 + 1)]
                for c in cells:
                    if self.occ.get(c) == "street":
                        self.streets.pop(c, None)
                        self.street_level.pop(c, None)
                        self.occ.pop(c, None)
            nb = dict(mem[0])
            nb.update({"x0": x0, "z0": z0, "x1": x1, "z1": z1, "d": dd, "super": [m["id"] for m in mem], "reserved_for": kind,
                       "tier": max(m.get("tier", 1) for m in mem)})
            if kind != "castle":
                nb["district"] = "civic"
            for m in mem:
                blocks.remove(m)
            blocks.append(nb)
            ids = {m["id"] for m in mem[1:]}
            self.districts = [d_ for d_ in self.districts if d_["id"] not in ids]
            for d_ in self.districts:
                if d_["id"] == nb["id"]:
                    d_.update({"x0": x0, "z0": z0, "x1": x1, "z1": z1, "type": nb["district"], "tier": nb["tier"]})
            out.append(nb)
        return out

    def _mega_setback(self, bl, a):
        return 2

    def _mega_block3(self, bl, a, extra):
        """An archetype of the library centred in a whole block, its door toward the town centre."""
        rng = self.rng
        bw = bl["x1"] - bl["x0"] + 1
        bd = bl["z1"] - bl["z0"] + 1
        mx, mz = (bl["x0"] + bl["x1"]) / 2.0, (bl["z0"] + bl["z1"]) / 2.0
        dx, dz = self.cx - mx, self.cz - mz
        if abs(dx) < 2 and abs(dz) < 2:
            rot = N_
        elif abs(dx) > abs(dz):
            rot = E_ if dx > 0 else W_
        else:
            rot = S_ if dz > 0 else N_
        rot = self._mega_side(bl, rot)
        sb = self._mega_setback(bl, a)
        (wl, wh), (dl, dh) = a.size
        for r_ in [rot] + [q for q in (N_, E_, S_, W_) if q != rot]:
            avail_w = (bw if r_ in (N_, S_) else bd) - 2
            avail_d = (bd if r_ in (N_, S_) else bw) - sb - 1
            w = min(avail_w, wh)
            d = min(avail_d, dh)
            if w >= a.min_size[0] and d >= a.min_size[1]:
                rot = r_
                break
        else:
            return False
        tier = bl.get("tier", 2)
        if a.role in ("civic", "temple", "tower"):
            tier = max(tier, 2)
        bl["mega"] = a.id
        lo, hi = a.floors_for(tier, self.tech, self.culture, (1, 2))
        spec = {"kind": a.kind, "arch": a.id, "culture": self.culture, "tier": tier, "tech": self.tech, "variant": bl.get("variant", 0),
                "seed": int(hash64(self.seed, self.t["id"], "mega3", bl["i"], bl["j"]) % 2147483647), "gen": GEN3, "w": w, "d": d,
                "floors": rng.randint(lo, hi), "district": bl.get("district"), "quarter": bl.get("quarter")}
        if self.era:
            spec["era"] = self.era
        spec.update(extra or {})
        stations = list(a.stations) or (list(STORES[a.store]["stations"]) if a.store in STORES else [])
        if stations:
            spec["stations"] = stations
        if a.store:
            spec["store_id"] = a.store
            spec["store"] = a.label_for(self.culture, self.tech)
        spec["name"] = self._great_name(a)
        spec["residents"] = a.default_residents()
        fw, fd = (w, d) if rot in (N_, S_) else (d, w)
        px0 = bl["x0"] + max(0, (bw - fw) // 2)
        pz0 = bl["z0"] + max(0, (bd - fd) // 2)
        if rot == N_:
            pz0 = bl["z0"] + sb
        elif rot == S_:
            pz0 = bl["z1"] - sb - fd + 1
        elif rot == E_:
            px0 = bl["x1"] - sb - fw + 1
        else:
            px0 = bl["x0"] + sb
        plot = {"x0": px0, "z0": pz0, "x1": px0 + fw - 1, "z1": pz0 + fd - 1, "rot": rot, "spec": spec, "mega": True,
                "district": bl["district"], "block": bl["id"], "tier": tier, "assigned": True, "kind": a.kind, "arch": a.id,
                "store": a.store, "label": a.label_for(self.culture, self.tech), "name": spec["name"], "quarter": bl.get("quarter")}
        self.plots.append(plot)
        self._front_path(plot, sb)
        return True

    def _great_name(self, a):
        town = self.t.get("name") or "the Town"
        lab = a.label_for(self.culture, self.tech)
        fam = self._family()
        return {"capitol": "%s of %s" % (lab, town), "great_temple": "%s of %s" % (lab, town), "academy": "%s %s" % (town, lab),
                "hospital": "%s %s" % (town, lab), "skyscraper": "%s Tower" % fam, "office_block": "%s Building" % fam,
                "arcology": "%s %s" % (town, lab), "mall": "%s %s" % (town, lab), "factory": "%s Works" % fam,
                "foundry": "%s %s" % (fam, lab), "power_station": "%s %s" % (town, lab), "media_tower": "%s %s" % (town, lab),
                "noble_palace": "%s of %s" % (lab, town), "warehouse": "%s Warehouse" % fam, "barracks": "%s Barracks" % town,
                "android_factory": "%s Android Works" % fam, "android_recycler": "%s Reclamation" % town, "android_house": "%s No. %d" % (lab, 2 + len(town) % 7),
                "stone_keep": "%s Keep" % town, "ashen_scrap_fort": "%s Fort" % fam, "sun_bazaar": "%s %s" % (town, lab),
                "grand_arch": "%s of %s" % (lab, town), "castle": "%s %s" % (town, lab)}.get(
            a.id, "%s %s" % (town, lab))

    # ------------------------------------------------------------------ stores and services
    def _assign_stores(self, plots, demand):
        MIN = {"shop": (7, 6), "workshop": (7, 6), "tavern": (9, 8), "temple": (7, 8), "townhall": (8, 8), "library": (7, 7),
               "school": (7, 7), "clinic": (7, 7), "bank": (7, 7), "exchange": (8, 7), "guardhouse": (7, 7), "guildhall": (8, 7),
               "manor": (11, 9), "music_hall": (9, 9), "barn": (9, 8), "stables": (9, 7), "cafe": (8, 7), "noodle": (7, 7),
               "arcade": (8, 8), "konbini": (7, 7), "museum": (9, 9), "lodge": (8, 8)}
        for store in demand:
            info = STORES[store]
            a = self._store_arch(store)
            if a is None:
                continue
            pl = self._pick_plot(plots, info["pref"], a.min_size[0], a.min_size[1])
            if pl is None or not self._fits_lot(pl, a):
                small = CAT.ARCHETYPES.get(CAT.STORE_ARCH.get(store, ""))
                if small is not None and small is not a:
                    a = small
                    pl = self._pick_plot(plots, info["pref"], a.min_size[0], a.min_size[1])
            if pl is None or not self._fits_lot(pl, a):
                continue
            self._take(pl, a, store=store, label=info["label"], stations=list(info["stations"]))

    def _assign_civic(self, plots):
        for (aid, pref, count) in CIVIC:
            n = count(self)
            if n <= 0 or not self._ok(aid):
                continue
            a = self.cat[aid]
            for _ in range(n):
                pl = self._pick_civic(plots, pref, a)
                if pl is None:
                    break
                st = list(a.stations) or (list(STORES[a.store]["stations"]) if a.store in STORES else [])
                self._take(pl, a, store=a.store, label=a.label_for(self.culture, self.tech), stations=st)

    def _fits_lot(self, pl, a):
        return pl["front_w"] - 2 >= a.min_size[0] and pl["front_d"] - 3 >= a.min_size[1]

    def _front_level(self, pl):
        """The widest street the lot faces (0 lane .. 3 the main avenue)."""
        rot = pl["rot"]
        cells = []
        if rot == N_:
            cells = [(x, pl["z0"] - k) for x in range(pl["x0"], pl["x1"] + 1) for k in (1, 2, 3)]
        elif rot == S_:
            cells = [(x, pl["z1"] + k) for x in range(pl["x0"], pl["x1"] + 1) for k in (1, 2, 3)]
        elif rot == E_:
            cells = [(pl["x1"] + k, z) for z in range(pl["z0"], pl["z1"] + 1) for k in (1, 2, 3)]
        else:
            cells = [(pl["x0"] - k, z) for z in range(pl["z0"], pl["z1"] + 1) for k in (1, 2, 3)]
        return max([self.street_level.get(c, -1) for c in cells] + [-1])

    def _pick_civic(self, plots, pref, a):
        """A lot where a town would put this service."""
        best = None
        for pl in plots:
            if pl.get("assigned") or pl.get("merged") or not self._fits_lot(pl, a):
                continue
            mx, mz = (pl["x0"] + pl["x1"]) / 2.0, (pl["z0"] + pl["z1"]) / 2.0
            dist = math.hypot(mx - self.cx, mz - self.cz) / max(1.0, self.R)
            dk = self._district_key(pl)
            lvl = self._front_level(pl)
            if pref == "avenue":
                sc = -2.0 * max(0, lvl) + dist * 1.5 + (0 if dk in ("commercial", "civic") else 1.0)
            elif pref == "gate":
                sc = -3.0 * dist - 1.0 * max(0, lvl) + (0.5 if dk in ("noble",) else 0)
            elif pref == "edge":
                sc = -3.0 * dist + (0 if dk in ("industrial", "farm", "poor", "slum") else 1.0)
            elif pref == "station":
                sc = -2.5 * (1.0 if lvl >= 3 else 0.0) - 2.0 * dist + (0 if 0.45 < dist < 1.0 else 1.5)
            elif pref == "civic":
                sc = dist * 2.0 + (0 if dk in ("civic", "commercial") else 1.5)
            elif pref == "commercial":
                sc = dist * 1.5 + (0 if dk in ("commercial", "civic") else 1.5)
            elif pref == "industrial":
                sc = (0 if dk == "industrial" else 2.0) + dist * 0.3
            elif pref == "outskirts":
                sc = -2.0 * dist + (0 if dk in ("farm", "residential") else 1.0)
            else:   # residential
                sc = (0 if dk in ("residential", "poor", "rich") else 1.5) + abs(dist - 0.55)
            sc += self.arch_rng.random() * 0.5
            if best is None or sc < best[0]:
                best = (sc, pl)
        return best[1] if best else None

    def _take(self, pl, a, store=None, label=None, stations=None):
        pl["assigned"] = True
        pl["arch"] = a.id
        pl["kind"] = a.kind
        pl["store"] = store
        (wl, wh), (dl, dh) = a.size
        pl["bw"] = max(a.min_size[0], min(wh, pl["front_w"] - 2))
        pl["bd"] = max(a.min_size[1], min(dh, pl["front_d"] - 3))
        if a.role in ("civic", "temple"):
            pl["tier"] = max(pl["tier"], 2)
        if stations:
            pl["stations"] = list(stations)
        pl["label"] = a.label_for(self.culture, self.tech) if a.labels or not label else label
        fams = self.t.get("families") or [N.surname(self.name_rng, self.culture)]
        pl["owner_family"] = self.name_rng.choice(fams)
        if store and store in STORES:
            pl["name"] = self._store_name(store, STORES[store], pl["owner_family"])
            if a.labels.get(self.culture) and a.role in ("civic",):
                pl["name"] = "%s %s" % (self.t.get("name") or "", a.label_for(self.culture, self.tech))
        else:
            pl["name"] = "%s %s" % (self.t.get("name") or "", pl["label"])

    # ------------------------------------------------------------------ homes
    def _assign_home(self, pl):
        rng = self.rng
        fw, fd = pl["front_w"], pl["front_d"]
        q = self.quarter_of.get(id(pl)) or self._plot_quarter(pl)
        dist_t = pl["district"]
        if dist_t == "farm" and fw >= 11 and fd >= 11 and rng.random() < 0.5:
            pl["kind"] = "field"
            pl["bw"], pl["bd"] = fw - 2, fd - 2
            pl["crop"] = rng.choice(FIELD_CROPS.get(self.culture, ["wheat"]))
            pl["assigned"] = True
            return
        if rng.random() < (0.07 if self.type not in ("metropolis", "city") else 0.035) and not self.ruined:
            pl["kind"] = "lot"
            pl["assigned"] = True
            return
        if fw - 2 < 5 or fd - 3 < 5:
            pl["kind"] = "lot"
            pl["assigned"] = True
            return
        choices = HOMES.get(q) or HOMES["residential"]
        fits = lambda a: self._fits_lot(pl, a)
        a = self._pick(choices, fits)
        if a is None:
            # (a lot too small for the quarter's homes: a cottage - a shack only where the poor live)
            poor = q in ("slum", "workers_quarter") and pl.get("tier", 1) <= 0
            a = self._pick([("family_house", 1), ("cottage", 3)] + ([("shack", 4)] if poor else []), fits) or \
                self._pick([("shack", 1)], fits)
        if a is None:
            pl["kind"] = "lot"
            pl["assigned"] = True
            return
        pl["arch"] = a.id
        pl["kind"] = a.kind
        (wl, wh), (dl, dh) = a.size
        pl["bw"] = max(a.min_size[0], min(wh, fw - 2))
        pl["bd"] = max(a.min_size[1], min(dh, fd - 3))
        r = a.residents if a.residents is not None else (1, 4)
        pl["residents"] = rng.randint(r[0], r[1]) if isinstance(r, (tuple, list)) else int(r)
        pl["assigned"] = True

    # ------------------------------------------------------------------ specs
    def _finalize_plot(self, pl):
        kind = pl["kind"]
        if kind == "lot":
            pl["spec"] = None
            self.plots.append(pl)
            return
        a = CAT.ARCHETYPES.get(pl.get("arch")) if pl.get("arch") else None
        rot = pl["rot"]
        bw, bd = pl["bw"], pl["bd"]
        sb = 2 if kind not in ("field", "plaza", "graveyard", "garden") else 1
        if kind == "pagoda":
            sb = 4
        fw, fd = (bw, bd) if rot in (N_, S_) else (bd, bw)
        if rot == N_:
            ox0 = pl["x0"] + (pl["x1"] - pl["x0"] + 1 - fw) // 2
            oz0 = pl["z0"] + sb
        elif rot == S_:
            ox0 = pl["x0"] + (pl["x1"] - pl["x0"] + 1 - fw) // 2
            oz0 = pl["z1"] - sb - fd + 1
        elif rot == E_:
            ox0 = pl["x1"] - sb - fw + 1
            oz0 = pl["z0"] + (pl["z1"] - pl["z0"] + 1 - fd) // 2
        else:
            ox0 = pl["x0"] + sb
            oz0 = pl["z0"] + (pl["z1"] - pl["z0"] + 1 - fd) // 2
        q = self.quarter_of.get(id(pl)) or self._plot_quarter(pl)
        spec = {"kind": kind, "culture": self.culture, "tier": pl["tier"], "tech": self.tech, "variant": pl.get("variant", 0),
                "w": bw, "d": bd, "seed": int(hash64(self.seed, self.t["id"], "plot3", pl["x0"], pl["z0"]) % 2147483647), "gen": GEN3,
                "district": pl.get("district"), "quarter": q}
        if a is not None:
            spec["arch"] = a.id
        if self.era:
            spec["era"] = self.era
        if kind == "field":
            spec["crop"] = pl.get("crop", "wheat")
        if pl.get("special"):
            spec.update(pl.get("extra") or {})
            spec["name"] = pl.get("label")
            if kind == "graveyard":
                spec["graves"] = self._grave_texts()
            if kind == "plaza":
                spec["statue"] = self._statue_text()
                spec["tier"] = max(1, pl["tier"])
        if pl.get("stations"):
            spec["stations"] = list(pl["stations"])
            spec["name"] = pl.get("name")
            spec["store"] = pl.get("label")
            if pl.get("store"):
                spec["store_id"] = pl["store"]
        elif a is not None and a.role not in ("home",) and pl.get("name"):
            spec["name"] = pl.get("name")
        if pl.get("residents") is not None:
            spec["residents"] = pl["residents"]
        elif a is not None:
            spec["residents"] = a.default_residents()
        if self.ruined:
            spec["ruined"] = True
        pl.update({"x0": ox0, "z0": oz0, "x1": ox0 + fw - 1, "z1": oz0 + fd - 1, "spec": spec, "quarter": q})
        pl["mega"] = bool(pl.get("special")) or kind == "field"
        self.plots.append(pl)
        self._front_path(pl, sb)
