"""Economy: town markets, stores, trade, production and the stock market.

* Every town keeps supply/demand per traded good; prices drift toward
  value x (demand / supply)^elasticity, with exotic goods (made by other
  cultures) dearer the further they travel.
* Every store building has a stock that matches its trade and its street:
  poor districts sell cheap, worn and second-hand goods, rich districts sell
  new and luxury goods.  Pawnshops buy almost anything - so their shelves fill
  with the weapons, jewellery and sketchy items that NPCs (thieves, gamblers,
  the desperate) sell to them.
* Selling resources to a town raises your 'intimacy' with it and feeds its
  development; buying and selling clothing always degrades it one quality level.
* NPC workers produce goods at their own station from recipes; NPC shoppers
  buy what they need with the money in their wallets.
* The stock market lists the big businesses of the world.  Prices move with
  order flow from NPC traders (momentum, value, insider and panic strategies
  chosen by persona), fundamentals (town prosperity) and director events.  A
  small neural network learns to predict returns and analytical traders use it.
"""
import json
import math
import os
import random

from ..core import turns as TURNS
from ..core.rng import hash64, clamp
from ..items import items as I
from ..items import clothing as C
from ..items import crafting as K
from ..ai.nn import MLP
from ..world import names as N
from ..persist import writer

STORE_GOODS = {
    "general_store": ["bread", "apple", "torch", "rope", "bucket", "bandage", "candle", "soap", "water_flask", "seed_wheat", "seed_potato",
                      "stone_axe", "stone_pickaxe", "wood_hoe", "salt", "flour", "cards", "canned_beans", "b:chest", "b:planks_oak", "nails"],
    "bakery": ["bread", "rye_bread", "sweet_roll", "apple_pie", "meat_pie", "cake", "flour"],
    "butchery": ["raw_beef", "raw_pork", "raw_mutton", "raw_chicken", "cooked_beef", "cooked_pork", "cooked_chicken", "tallow", "hide"],
    "greengrocer": ["apple", "pear", "carrot", "potato", "cabbage", "tomato", "onion", "berries", "grapes", "melon_slice", "pumpkin_slice"],
    "fish_market": ["raw_trout", "raw_cod", "raw_salmon", "raw_eel", "raw_catfish", "cooked_cod", "cooked_salmon", "bait", "salt"],
    "creamery": ["cheddar", "brie", "blue_cheese", "goat_cheese", "cheese_wheel", "butter", "milk_bottle", "egg"],
    "eatery": ["stew", "porridge", "meat_pie", "mushroom_soup", "baked_potato", "coffee", "tea", "juice", "bread"],
    "brewery": ["ale", "beer", "stout", "mead", "cider", "wine", "white_wine", "mushroom_wine", "whiskey", "moonshine"],
    "tavern": ["ale", "beer", "wine", "mushroom_wine", "whiskey", "mead", "stew", "bread", "goblet", "glass_goblet", "cards", "dice"],
    "smithy": ["iron_pickaxe", "iron_axe", "iron_shovel", "iron_hoe", "iron_knife", "iron_hammer", "nails", "iron_ingot", "copper_pickaxe",
               "bronze_axe", "@blades", "@blades", "iron_sickle", "bucket"],
    "carpentry": ["b:planks_oak", "b:planks_pine", "b:chest", "b:chair", "b:table", "b:door_wood", "b:fence_oak", "stick", "b:ladder",
                  "b:barrel", "toy_horse", "wooden_shield"],
    "weavery": ["cloth_linen", "cloth_cotton", "cloth_wool", "cloth_canvas", "thread", "wool", "rope", "b:wool_white", "b:carpet_red"],
    "clothier": ["@garments"],
    "boutique": ["@garments", "perfume", "makeup_kit", "ring_silver"],
    "tannery": ["leather", "hide", "fur", "saddle", "leash"],
    "pottery": ["clay_pot", "jug", "plate", "brick", "b:terracotta", "b:potted_plant"],
    "glassworks": ["glass_bottle", "glass_goblet", "goblet", "b:glass", "b:window_frame", "lens", "b:stained_glass"],
    "apothecary": ["healing_salve", "antidote", "laudanum", "smelling_salts", "stimulant_tonic", "sleeping_draught", "calm_potion",
                   "bandage", "emetic", "night_eye", "vigor_potion"],
    "jeweler": ["ring_gold", "ring_silver", "necklace", "pendant", "engagement_ring", "gem_ruby", "gem_sapphire", "gem_emerald",
                "gem_amethyst", "gem_topaz", "gem_quartz", "gold_nugget", "pocket_watch"],
    "print_shop": ["paper", "book_blank", "book", "newspaper", "ink", "map_scroll"],
    "scriptorium": ["parchment", "book", "quill", "ink", "map_scroll", "letter"],
    "chandlery": ["candle", "soap", "beeswax", "tallow", "lye"],
    "apiary": ["honey_jar", "honeycomb", "beeswax", "mead", "candle"],
    "dyeworks": ["dye_red", "dye_blue", "dye_yellow", "dye_green", "dye_purple", "dye_black", "dye_white", "dye_orange", "dye_pink",
                 "dye_cyan", "dye_brown", "dye_gray"],
    "mill": ["flour", "sugar", "animal_feed", "wheat", "barley"],
    "masonry": ["b:stone_bricks", "b:cobblestone", "b:marble", "b:sandstone_bricks", "b:bricks", "b:stone_wall", "b:slab_stone",
                "b:stairs_stone", "plaster_mix", "mortar", "b:gravestone"],
    "gunsmith": ["@guns", "@guns", "@guns", "@guns", "@ammo", "@ammo", "@ammo", "casing_brass", "primer", "bullet_lead", "gunpowder"],
    "machine_shop": ["gear", "spring", "clockwork", "pipe_section", "wire", "b:pipe", "b:gear_block", "compass", "spyglass", "lockpick",
                     "@prods", "battery_pack", "cell_core"],
    "pawnshop": ["@pawn"],
    "clinic": ["bandage", "healing_salve", "laudanum", "splint", "tourniquet", "antidote", "smelling_salts"],
    "temple": ["candle", "book", "b:candle"],
    "library": ["book", "map_scroll", "paper", "ink"],
    "barbershop": ["soap", "perfume", "makeup_kit"],
    "armory": ["@armor", "wooden_shield", "@melee", "@melee", "@melee", "@melee"],
    "bowyer": ["bow", "arrow", "crossbow", "bolt", "fishing_rod"],
    "seed_store": ["seed_wheat", "seed_carrot", "seed_potato", "seed_flax", "seed_cabbage", "seed_grape", "seed_hops", "seed_cotton",
                   "seed_barley", "seed_tomato", "seed_coffee", "seed_tobacco", "@flower_seeds", "sapling_oak", "sapling_birch",
                   "sapling_pine", "animal_feed", "iron_hoe", "bucket"],
    "lumber_yard": ["b:log_oak", "b:log_birch", "b:log_pine", "b:planks_oak", "b:planks_pine", "stick", "charcoal"],
    "florist": ["@flowers", "bouquet", "wreath", "b:potted_plant", "@flower_seeds"],
    "stables": ["saddle", "leash", "animal_feed", "b:hay_bale", "@prods", "battery_pack"],
    "hunting_lodge": ["raw_venison", "raw_rabbit", "hide", "fur", "bow", "arrow", "feather", "bone", "@hunting", "@ammo"],
    "wool_farm": ["wool", "raw_mutton", "milk", "cloth_wool", "thread"],
    "music_hall": ["lute", "fiddle", "flute", "drum", "note"],
    "builders_guild": ["b:planks_oak", "b:bricks", "b:stone_bricks", "b:glass", "b:door_wood", "b:plaster_white", "nails", "b:roof_red",
                       "b:stairs_oak", "b:window_frame"],
    "mill_market": ["flour"],
    "mining_office": ["coal", "raw_iron", "raw_copper", "raw_tin", "iron_pickaxe", "torch", "b:ladder"],
    "town_hall": ["deed", "map_scroll", "newspaper"],
    "bank": [], "exchange": ["stock_certificate"], "guardhouse": [], "school": ["book", "paper", "quill"],
    "market_hall": ["bread", "apple", "carrot", "potato", "cheddar", "raw_beef", "raw_trout", "flower_item", "honey_jar", "egg", "milk_bottle"],
    "bank_hq": [], "manor_office": [],
    # generation 2
    "coffee_shop": ["coffee", "espresso", "latte", "hot_cocoa", "tea", "croissant", "muffin", "juice", "b:coffee_cup"],
    "noodle_bar": ["ramen", "onigiri", "tea", "bottled_tea", "beer"],
    "convenience_store": ["instant_noodles", "onigiri", "bottled_tea", "canned_beans", "bread", "water_flask", "candle", "soap",
                          "bandage", "cigarettes", "newspaper", "cards", "juice"],
    "arcade": ["arcade_token", "juice", "bottled_tea", "cards", "dice"],
    "museum": ["museum_ticket", "book", "map_scroll", "glyph_tablet"],
    "explorers_lodge": ["map_scroll", "compass", "spyglass", "field_journal", "expedition_pack", "b:bedroll", "rope", "torch",
                        "water_flask", "ration", "bandage", "b:campfire", "@blades", "@sidearm", "@finds"],
    # the androids (sentient/androids): what keeps one going, and the machines a head can be put into (the units themselves, their parts
    # and the mending of them: androids/works.py, its own window at the desk and the cradle)
    "android_factory": ["power_cell", "power_cell", "coolant", "shell_polish", "servo_core", "b:charge_dock", "b:android_rack", "b:cortex_terminal",
                        "b:head_plinth", "b:head_jukebox", "wire", "gear", "b:head_clock", "b:head_mirror", "b:head_switch", "b:head_examiner", "b:head_safe", "b:head_appraiser", "b:head_tutor",
                        "b:head_organ", "b:head_cradle", "b:head_chess", "b:head_range", "b:head_press", "b:head_mender", "rig_lantern", "rig_staff", "rig_ledger", "rig_horn", "rig_drip"],
    "android_recycler": ["scrap_metal", "scrap_metal", "servo_core", "gear", "wire", "power_cell", "b:limb_bin", "b:body_stand", "b:head_harness",
                         "b:head_lamp", "b:iron_post", "b:head_sign", "b:head_scarecrow", "persona_lattice", "b:head_toaster", "b:head_fountain", "b:head_boiler", "b:head_striker", "b:head_teller",
                         "b:head_arcade", "b:head_hatstand", "b:head_planter", "b:head_vane", "b:head_siren", "b:head_beer", "b:head_tank", "b:head_confessor", "rig_lantern", "rig_frame", "rig_fork", "rig_kite",
                         "rig_censer", "rig_whisper", "rig_shield", "rig_trap", "rig_puppet",
                         "b:head_tuner", "b:head_furnace", "b:head_scraper", "b:head_trophy", "b:head_dreadful", "b:head_pawn", "b:head_merry"],
}
# what else is on the shelves where people know how to make it: a modern town's armoury sells guns too (a gunsmith of its own
# is a thing of the big cities), a village store keeps cartridges for the farms' shotguns - {store: (technology, goods)}
MODERN_GOODS = {"armory": (0.5, ["@guns", "@guns", "@guns", "@ammo"]), "general_store": (0.3, ["@ammo"]), "bowyer": (0.42, ["@hunting", "@ammo"])}
STALL_GOODS = {"grocer_stall": "greengrocer", "butcher_block": "butchery", "fishmonger_table": "fish_market", "florist_bench": "florist",
               "cheese_press": "creamery", "bakery_oven": "bakery", "general_counter": "general_store", "pawn_counter": "pawnshop",
               "gunsmith_bench": "gunsmith"}
PAWN_POOL = ["@pawnarms", "@pawnarms", "@pawnarms", "brass_knuckles", "crowbar", "stolen_watch", "stolen_jewelry", "ring_silver",
             "necklace", "pocket_watch", "lute", "fiddle", "cards", "dice", "lockpick", "contraband", "forged_papers", "iron_axe",
             "compass", "spyglass", "perfume", "smartphone", "briefcase", "@ammo"]
SECTOR = {"bakery": "food", "butchery": "food", "greengrocer": "food", "fish_market": "food", "creamery": "food", "eatery": "food",
          "brewery": "drink", "tavern": "drink", "smithy": "metal", "gunsmith": "arms", "armory": "arms", "machine_shop": "industry",
          "glassworks": "industry", "jeweler": "luxury", "boutique": "luxury", "clothier": "textile", "weavery": "textile",
          "bank": "finance", "bank_hq": "finance", "exchange": "finance", "market_hall": "trade", "general_store": "trade",
          "factory": "industry", "print_shop": "media", "builders_guild": "construction", "masonry": "construction",
          "coffee_shop": "food", "noodle_bar": "food", "convenience_store": "trade", "arcade": "leisure", "museum": "media",
          "explorers_lodge": "trade", "android_factory": "industry", "android_recycler": "industry"}
TIER_MARKUP = [0.8, 0.92, 1.0, 1.25, 1.55]


def _till(s, way, key=None, aloud=False):
    """What somebody on the player's belt who can count does to a price, and somebody on the shopkeeper's (androids/rigs.py)."""
    from ..androids import hooks
    return hooks.till(s, way, key, aloud)


class Economy:
    def __init__(self, session):
        self.s = session
        self.path = os.path.join(session.dir, "economy.json")
        self.markets = {}
        self.stores = {}
        self.companies = []
        self.history_idx = []
        self.predictor = MLP([8, 10, 1], out="linear", seed=session.seed & 0xffff, lr=0.005)
        self.timer, self.market_timer = TURNS.start(0.9), TURNS.start(0.4)       # (core/turns.py: each in a step of its own)
        self.rng = random.Random(hash64(session.seed, "economy"))
        self.events = []
        self.traders = {}
        self.sentiment = 0.0

    # ------------------------------------------------------------------ persistence
    def genesis(self):
        self._make_companies()

    def save(self):
        d = {"markets": self.markets, "stores": self.stores, "companies": self.companies, "predictor": self.predictor.to_json(),
             "events": self.events[-200:], "traders": self.traders, "sentiment": self.sentiment}
        writer.write_json(self.path, d)

    def restore(self):
        writer.flush()                    # read back what was just saved, not an older copy
        try:
            with open(self.path, "r", encoding="utf-8") as f:
                d = json.load(f)
        except (OSError, ValueError):
            self._make_companies()
            return
        self.markets = d.get("markets", {})
        self.stores = d.get("stores", {})
        self.companies = d.get("companies", [])
        if d.get("predictor"):
            self.predictor = MLP.from_json(d["predictor"])
        self.events = d.get("events", [])
        self.traders = d.get("traders", {})
        self.sentiment = d.get("sentiment", 0.0)
        if not self.companies:
            self._make_companies()

    # ------------------------------------------------------------------ markets & prices
    def market(self, tid):
        m = self.markets.get(tid)
        if m is None:
            m = {}
            self.markets[tid] = m
        return m

    def _exotic(self, tid, key):
        t = self.s.town_by_id.get(tid)
        d = I.get(key)
        if not t or not d:
            return 1.0
        cult = t.get("culture")
        tags = d["tags"]
        mult = 1.0
        if "exotic" in tags or "spice" in tags:
            mult *= 1.8 if cult != "sun" else 0.8
        if key in ("fur", "fur_hat") and cult not in ("frost", "stone"):
            mult *= 1.5
        if key in ("coffee_beans", "coffee", "tobacco_leaf") and cult not in ("sun", "verdant"):
            mult *= 1.6
        if "firearm" in tags and t.get("tech", 0.4) < 0.5:
            mult *= 2.2
        if key.startswith("gem_") and cult == "stone":
            mult *= 0.75
        if key in ("smartphone",) and cult != "meridian":
            mult *= 2.0
        return mult

    def price(self, tid, inst):
        key = inst["k"]
        if key.startswith("cloth:"):
            base = C.value_of(inst)
        else:
            base = I.value_of(inst)
        m = self.market(tid).get(key)
        mult = 1.0
        if m:
            mult = clamp((m["d"] + 1.0) / (m["s"] + 1.0), 0.4, 3.0) ** 0.35
        return round(max(0.05, base * mult * self._exotic(tid, key)), 2)

    def _flow(self, tid, key, supply=0.0, demand=0.0):
        m = self.market(tid)
        e = m.get(key)
        if e is None:
            e = {"s": 10.0, "d": 10.0}
            m[key] = e
        e["s"] = max(0.0, e["s"] + supply)
        e["d"] = max(0.0, e["d"] + demand)

    # ------------------------------------------------------------------ stores
    def forget_store(self, key):
        """The building's kind of store changed (a profession block went in or out): rebuild it on next use."""
        self.stores.pop(key, None)

    def store(self, key):
        st = self.stores.get(key)
        if st is not None:
            return st
        e = self.s.townreg.by_key.get(key)
        if not e:
            return None
        stype = e.get("store") or ("market_hall" if e.get("kind") == "market_hall" else None)
        if not stype and e.get("kind") == "plaza":
            stype = "market_hall"
        if not stype:
            return None
        tid = key.split(":")[0]
        st = {"key": key, "tid": tid, "type": stype, "tier": int(e.get("tier", 2)), "inv": [], "cash": 120.0 + 80.0 * e.get("tier", 2),
              "owner": e.get("owner"), "vendor": None, "name": e.get("name") or e.get("label") or stype, "restock_t": 0.0,
              "sold": 0, "bought": 0}
        self.stores[key] = st
        self._restock(st, full=True)
        return st

    def _gen_goods(self, st, rng, n):
        stype = st["type"]
        tier = st["tier"]
        t = self.s.town_by_id.get(st["tid"]) or {}
        goods = self._goods(stype, t)
        out = []
        q_base = 1 + (4 - tier) * 0.9
        for _ in range(n):
            g = rng.choice(goods)
            if g == "@garments":
                for sex in ("f", "m"):
                    tags = {"destitute": 1.0, "practical": 0.6} if tier <= 0 else {"practical": 0.6, "casual": 0.5} if tier == 1 else \
                        {"casual": 0.6, "neat": 0.5} if tier == 2 else {"elegant": 0.8, "formal": 0.6, "refined": 0.5} if tier == 3 else \
                        {"elegant": 1.0, "formal": 0.9, "aristocratic": 0.8, "flashy": 0.4}
                    if stype == "boutique":
                        tags["trendy"] = 0.8
                        tags["flashy"] = tags.get("flashy", 0) + 0.4
                    slot = rng.choice(["outer_top", "outer_bottom", "feet_outer", "jacket", "hat", "inner_top", "inner_bottom", "feet_inner", "face"])
                    key = C.pick(slot, rng, sex, tags, None, t.get("culture", "hearth"), tier, "spring")
                    if key:
                        q = int(round(clamp(q_base + rng.uniform(-0.6, 0.8), 1, 5)))
                        out.append(C.own_stock(C.garment(key, rng, q), t.get("culture", "hearth"), sex, tags, tier))
                continue
            if g == "@pawn":
                k = rng.choice(PAWN_POOL)
                if k.startswith("@"):
                    out += self._arsenal(st, rng, k, t, tier)
                    continue
                inst = I.make(k, 1 if I.stack_size(k) == 1 else rng.randint(1, 6))
                out.append(inst)
                if rng.random() < 0.3:
                    tags = {"destitute": 0.6, "rough": 0.6, "casual": 0.4}
                    key = C.pick(rng.choice(["outer_top", "jacket", "feet_outer", "outer_bottom"]), rng, rng.choice("mf"), tags, None,
                                 t.get("culture", "hearth"), 1)
                    if key:
                        out.append(C.garment(key, rng, rng.randint(3, 5)))
                continue
            if g in ("@guns", "@melee", "@blades", "@prods", "@ammo", "@hunting", "@sidearm", "@pawnarms", "@finds"):
                out += self._arsenal(st, rng, g, t, tier)
                continue
            if g == "@armor":
                for key in ("chainmail", "helmet", "combat_boots", "leather_vest"):
                    if rng.random() < 0.5:
                        out.append(C.garment(key, rng, int(clamp(q_base, 1, 4))))
                continue
            if g == "@flowers" or g == "@flower_seeds":
                from ..life.genome import random_flower, flower_phenotype
                fg = random_flower(rng)
                ph = flower_phenotype(fg)
                k = "flower_item" if g == "@flowers" else "seed_flower"
                out.append(I.make(k, rng.randint(1, 5), g=fg.to_json(), col=ph["color"]))
                continue
            if not I.get(g):
                continue
            n_ = 1 if I.stack_size(g) == 1 else rng.randint(2, 12)
            inst = I.make(g, n_)
            if (I.get(g) or {}).get("cat") in ("tool", "weapon") and tier <= 1 and rng.random() < 0.5:
                inst["d"] = int(inst.get("d", 100) * rng.uniform(0.4, 0.8))  # second-hand tools in poor shops
            out.append(inst)
        return out

    def _tech(self, t):
        try:
            return float(self.s.townreg.tech_of(t)) if t else 0.45
        except Exception:
            return float(t.get("tech", 0.45))

    def _goods(self, stype, t):
        goods = STORE_GOODS.get(stype) or STORE_GOODS.get("general_store")
        tech, more = MODERN_GOODS.get(stype, (9.0, ()))
        return goods + list(more) if self._tech(t) >= tech else goods

    def _rounds(self, st):
        """Nobody sells a gun without rounds for it, or a prod without a battery: what the weapons on these shelves take is on
        them too (but for a pawnshop's, sold as they were brought in, and what only the Hollow make)."""
        if st["type"] == "pawnshop":
            return
        from ..items import weapongen as WG
        have = {i["k"] for i in st["inv"] if i}
        for inst in list(st["inv"]):
            w = WG.spec(inst)
            ammo = w["st"].get("ammo") if w else None
            if not ammo or ammo in have or ammo == "lumen_cell":
                continue
            have.add(ammo)
            r = random.Random(hash64(self.s.seed, st["key"], ammo, int(self.s.clock.t // 600)))
            st["inv"].append(I.make(ammo, r.randint(8, 30) if ammo not in ("cell_energy", "rail_slug", "battery_pack") else r.randint(2, 6)))

    def _arsenal(self, st, rng, g, t, tier):
        """The procedural arsenal on a shop's shelves (items/weapongen.py): what the town's own people make, at what its
        technology allows, finer the finer the shop (tier and station tier shift the rarity); ammunition that fits what is
        sold and what is carried hereabouts; a pawnshop's are second-hand and from anywhere."""
        from ..items import weapongen as WG
        culture = t.get("culture", "hearth")
        tech = self._tech(t)
        luck = min(1.0, max(0.0, (tier - 1) * 0.18 + (self._station_tier(st) - 1) * 0.15))
        seed = rng.getrandbits(32)
        if g == "@ammo":
            # rounds for the guns this town's makers build, and the common calibres
            makers = WG.culture_makers(culture)
            fk = WG._wpick(rng, makers)
            ak = WG.pick_archetype(rng, fk, tech, kinds={"gun", "energy"}) or "pistol"
            sample = WG.generate(seed=seed, faction=fk, archetype=ak, tech=tech)
            ammo = sample["w"]["st"].get("ammo") or "ammo_pistol"
            return [I.make(ammo, rng.randint(8, 30) if ammo not in ("cell_energy", "lumen_cell", "rail_slug", "battery_pack") else rng.randint(2, 6))]
        if g == "@finds":
            # an explorers' lodge: now and then a find brought back from the far places - a relic of the Keepers, a
            # prototype of the Lattice, something of the Hollow's - worn, unloaded, nobody here quite sure how it works
            if rng.random() > 0.45:
                return []
            fk = WG._wpick(rng, {"relic": 0.45, "proto": 0.3, "hollow": 0.25})
            inst = WG.generate(seed=seed, faction=fk, tech=max(tech, 0.85), luck=0.3)
            inst["d"] = max(1, int(inst["d"] * rng.uniform(0.35, 0.8)))
            inst["value"] = round(inst["value"] * 1.15, 2)
            if WG.ARCH.get(inst["w"]["a"], {}).get("kind") != "melee":
                inst["ld"] = 0
            return [inst]
        kinds = {"@guns": {"gun", "energy"}, "@melee": {"melee"}, "@blades": {"melee"}, "@hunting": {"gun"}, "@sidearm": {"gun", "energy"},
                 "@prods": None, "@pawnarms": None}[g]
        arch = None
        if g == "@prods":
            arch = rng.choice(["shockstick", "shockstick", "baton", "whip"])
        elif g == "@blades":
            arch = rng.choice(["knife", "knife", "machete", "sword", "axe"])
        elif g == "@hunting":
            arch = rng.choice(["rifle", "shotgun", "sniper", "knife"]) if tech > 0.45 else rng.choice(["blunderbuss", "knife", "spear"])
        elif g == "@sidearm":
            arch = "pistol" if tech > 0.42 else "knife"
        if g == "@pawnarms":
            # anything, from anywhere, used: what people sold to make ends meet
            fk = WG.pick_faction(rng, culture, tech + 0.15, allow_alien=rng.random() < 0.03)
            inst = WG.generate(seed=seed, faction=fk, tech=tech, luck=luck * 0.5)
            inst["d"] = max(1, int(inst["d"] * rng.uniform(0.3, 0.85)))
            inst["value"] = round(inst["value"] * 0.75, 2)
            inst["ld"] = 0 if WG.ARCH.get(inst["w"]["a"], {}).get("kind") != "melee" else inst.get("ld", 0)
            return [inst]
        makers = WG.culture_makers(culture)
        cand = {f: w for f, w in makers.items() if (arch is None or arch in WG.FACTIONS[f]["arch"]) and WG.FACTIONS[f]["tech"] <= tech + 0.25}
        if not cand:
            cand = {f: 1.0 for f, F in WG.FACTIONS.items() if f != "hollow" and (arch is None or arch in F["arch"]) and F["tech"] <= tech + 0.25}
        if not cand:
            cand = {"oldworld": 1.0}
        fk = WG._wpick(rng, cand)
        if arch is None:
            arch = WG.pick_archetype(rng, fk, tech, kinds=kinds)
        if arch is None or arch not in WG.FACTIONS[fk]["arch"]:
            arch = WG.pick_archetype(rng, fk, tech) or "knife"
        inst = WG.generate(seed=seed, faction=fk, archetype=arch, tech=tech, luck=luck)
        out = [inst]
        st_ = inst["w"]["st"]
        if st_.get("ammo") and WG.ARCH.get(arch, {}).get("kind") != "melee" and rng.random() < 0.6:
            out.append(I.make(st_["ammo"], max(2, min(I.stack_size(st_["ammo"]), WG.items_for(inst["w"], max(8, int(st_.get("mag", 6)) * 2))))))
        return out

    def _station_tier(self, st):
        """The best profession block of the store (owners upgrade them: better blocks, fuller shelves)."""
        e = self.s.townreg.by_key.get(st["key"]) if hasattr(self.s, "townreg") else None
        tiers = [int(a.get("tier", 1) or 1) for a in (e or {}).get("anchors", []) if a.get("k") == "station"]
        return max(tiers) if tiers else 1

    def _restock(self, st, full=False):
        rng = random.Random(hash64(self.s.seed, st["key"], int(self.s.clock.t // 600)))
        target = 10 + st["tier"] * 3 + (self._station_tier(st) - 1) * 4
        have = len(st["inv"])
        if not full and have >= target:
            return
        st["inv"] += self._gen_goods(st, rng, max(1, (target - have) if full else min(3, target - have)))
        st["inv"] = [i for i in st["inv"] if i and i.get("n", 0) > 0][:48]
        self._rounds(st)
        st["restock_t"] = self.s.clock.t

    def store_view(self, key, for_player=True):
        st = self.store(key)
        if st is None:
            return None
        tid = st["tid"]
        p = self.s.player
        disc = min(0.15, p.intimacy.get(tid, 0.0) / 400.0)
        standing = p.standing(tid)
        refuse = standing == "hunted"
        e = self.s.townreg.by_key.get(key)
        shut = e is not None and getattr(self.s, "life", None) is not None and not self.s.life.is_open(e) and self.s.life.locked(e) is not None
        markup = TIER_MARKUP[min(4, max(0, st["tier"]))] * (1.15 - disc) * (1.5 if standing == "hated" else 1.0) * _till(self.s, 1, key)
        items = []
        for i, inst in enumerate(st["inv"]):
            items.append({"i": i, "item": inst, "price": round(self.price(tid, inst) * markup, 2)})
        accepts = self.accepts(st)
        # what they would give for each thing in your pack: [slot] -> [item, price] (a weapon's own worth, a coat's quality)
        rate = self.sell_rate(st) * _till(self.s, -1, key)
        offers = [[x["k"], round(self.price(tid, x) * rate, 2)] if x else None for x in p.inv.slots]
        return {"key": key, "offers": offers, "name": st["name"], "type": st["type"], "tier": st["tier"], "cash": round(st["cash"], 2), "items": items,
                "refuse": refuse, "standing": standing, "intimacy": round(p.intimacy.get(tid, 0.0), 1), "accepts": accepts,
                "vendor": st.get("vendor"), "sell_rate": round(rate, 2),
                **({"refuse": True, "closed": self.s.life.opens(e), "hours": self.s.life.says(e)} if shut and for_player else {})}

    def accepts(self, st):
        if st["type"] == "pawnshop":
            return ["*"]
        goods = self._goods(st["type"], self.s.town_by_id.get(st["tid"]) or {}) if st["type"] in STORE_GOODS else []
        cats = set()
        for g in goods:
            if g in ("@guns", "@melee", "@blades", "@prods", "@hunting", "@sidearm", "@pawnarms", "@finds"):
                cats.add("weapon")
                cats.add("ammo")
                continue
            if g == "@ammo":
                cats.add("ammo")
                continue
            if g.startswith("@"):
                cats.add("cloth" if g in ("@garments", "@armor") else "flower")
                continue
            d = I.get(g)
            if d:
                cats.add(d["cat"])
        return sorted(cats)

    def sell_rate(self, st):
        p = self.s.player
        base = 0.35 if st["type"] == "pawnshop" else 0.5
        return base + p.skills.get("trade", 0.15) * 0.15 + min(0.1, p.intimacy.get(st["tid"], 0) / 500.0)

    def player_buy(self, key, idx, n=1):
        st = self.store(key)
        p = self.s.player
        if st is None or idx < 0 or idx >= len(st["inv"]):
            return False, "Nothing there."
        view = self.store_view(key)
        if view["refuse"]:
            return False, "The shopkeeper refuses to deal with you."
        inst = st["inv"][idx]
        price = view["items"][idx]["price"]
        _till(self.s, 1, key, aloud=True)
        n = max(1, min(int(n), inst["n"]))
        cost = round(price * n, 2)
        if p.wallet < cost:
            return False, "You can't afford that (%.2f)." % cost
        part = dict(inst)
        part["n"] = n
        if part["k"].startswith("cloth:"):
            C.degrade_on_trade(part)
        left = p.inv.add(part)
        if left is not None:
            if left["n"] == n:
                return False, "Your pack is full."
            n -= left["n"]
            cost = round(price * n, 2)
        inst["n"] -= n
        if inst["n"] <= 0:
            st["inv"].pop(idx)
        p.wallet = round(p.wallet - cost, 2)
        st["cash"] += cost
        st["sold"] += n
        self._pay_owner(st, cost * 0.35)
        self._flow(st["tid"], part["k"], supply=-n, demand=n)
        p.intimacy[st["tid"]] = min(100.0, p.intimacy.get(st["tid"], 0.0) + cost * 0.02)
        p.skills["trade"] = min(1.0, p.skills.get("trade", 0.15) + 0.002)
        return True, "Bought %d x %s for %.2f." % (n, I.name_of(part), cost)

    def player_sell(self, key, slot, n=1):
        st = self.store(key)
        p = self.s.player
        if st is None:
            return False, "No shop."
        if self.store_view(key)["refuse"]:
            return False, "The shopkeeper won't buy from you."
        inst = p.inv.slots[slot] if 0 <= slot < p.inv.size else None
        if not inst:
            return False, "Nothing to sell."
        acc = self.accepts(st)
        d = I.get(inst["k"])
        cat = "cloth" if inst["k"].startswith("cloth:") else ("flower" if inst["k"] == "flower_item" else (d["cat"] if d else "misc"))
        if "*" not in acc and cat not in acc and not (cat == "block" and "block" in acc):
            return False, "They don't trade in that here."
        n = max(1, min(int(n), inst["n"]))
        unit = self.price(st["tid"], inst) * self.sell_rate(st) * _till(self.s, -1, key, aloud=True)
        gain = round(unit * n, 2)
        if st["cash"] < gain:
            return False, "The shop can't afford it right now (%.2f in the till)." % st["cash"]
        part = p.inv.take_slot(slot, n)
        if part["k"].startswith("cloth:"):
            C.degrade_on_trade(part)
        self._add_stock(st, part)
        st["cash"] -= gain
        st["bought"] += n
        p.wallet = round(p.wallet + gain, 2)
        # selling resources builds intimacy with the town and feeds its development
        tid = st["tid"]
        p.intimacy[tid] = min(100.0, p.intimacy.get(tid, 0.0) + gain * 0.08)
        res = self._resource_class(part["k"])
        if res:
            self.s.townreg.donate(tid, res, gain * 0.2, by="player-trade")
        self._flow(tid, part["k"], supply=n)
        if d and "stolen" in d["tags"]:
            self.s.player.add_rep([tid], -1.0, "thief", 0.05)
        return True, "Sold %d x %s for %.2f." % (n, I.name_of(part), gain)

    def _resource_class(self, key):
        d = I.get(key)
        if not d:
            return "goods" if key.startswith("cloth:") else None
        tags = d["tags"]
        if d["cat"] == "food":
            return "food"
        if "wood" in tags or key.startswith("b:log") or key.startswith("b:planks"):
            return "wood"
        if d["cat"] in ("ore",) or "metal" in tags:
            return "ore"
        if key in ("b:cobblestone", "b:stone", "rock", "b:stone_bricks", "b:bricks", "brick"):
            return "stone"
        if "textile" in tags or "fiber" in tags:
            return "cloth"
        if d["cat"] in ("gem", "valuable"):
            return "luxury"
        if "fuel" in tags:
            return "fuel"
        return "goods"

    def _add_stock(self, st, inst):
        for s in st["inv"]:
            if s["k"] == inst["k"] and {k: v for k, v in s.items() if k != "n"} == {k: v for k, v in inst.items() if k != "n"}:
                if I.stack_size(s["k"]) > s["n"]:
                    s["n"] += inst["n"]
                    return
        st["inv"].append(inst)
        if len(st["inv"]) > 60:
            st["inv"].pop(0)

    def _pay_owner(self, st, amount):
        oid = st.get("owner")
        if not oid:
            return
        self.s.npcs.add_money(oid, amount)

    # ------------------------------------------------------------------ NPC trade & production
    def npc_buy(self, npc, key, want):
        st = self.store(key)
        if st is None or not st["inv"]:
            return False
        if want == "clothes":
            return self._npc_buy_clothes(npc, st)
        if want == "weapon":
            return self._npc_buy_weapon(npc, st)
        tid = st["tid"]
        best = None
        for i, inst in enumerate(st["inv"]):
            d = I.get(inst["k"])
            ok = False
            if want == "food":
                ok = bool(d and d.get("food") and "raw" not in d["tags"] and "drink" not in d["tags"]
                          and not (d.get("food") or {}).get("alcohol") and (d.get("food") or {}).get("nutrition", 0) >= 1)
            elif want == "drink":
                ok = bool(d and d.get("food") and "drink" in d["tags"])
            elif want == "clothes":
                ok = inst["k"].startswith("cloth:")
            elif want:
                ok = inst["k"] == want or bool(d and want in d["tags"])
            if not ok:
                continue
            price = self.price(tid, inst) * TIER_MARKUP[min(4, st["tier"])]
            if price <= npc.wallet:
                score = -price + (d.get("food", {}).get("nutrition", 0) if d and d.get("food") else 0) * 0.5
                if best is None or score > best[0]:
                    best = (score, i, price)
        if best is None:
            return False
        _, i, price = best
        inst = st["inv"][i]
        part = dict(inst)
        part["n"] = 1
        if part["k"].startswith("cloth:"):
            C.degrade_on_trade(part)
        if npc.inv.add(part) is not None:
            return False
        inst["n"] -= 1
        if inst["n"] <= 0:
            st["inv"].pop(i)
        npc.wallet = npc.wallet - price
        st["cash"] += price
        st["sold"] += 1
        self._pay_owner(st, price * 0.35)
        self._flow(tid, part["k"], supply=-1, demand=1)
        return True

    def _npc_buy_weapon(self, npc, st):
        """Someone who wants a weapon (to feel safe, to hunt, to look the part) buys the one they like best among what they
        can afford (ai/weaponmind.py appeal: protection, use, coolness, how it goes with what they wear), and rounds for it."""
        from ..items import weapongen as WG
        from ..ai import weaponmind as WM
        tid = st["tid"]
        markup = TIER_MARKUP[min(4, st["tier"])]
        best = None
        for i, inst in enumerate(st["inv"]):
            if WG.spec(inst) is None:
                continue
            price = self.price(tid, inst) * markup
            if price > npc.wallet * 0.8:
                continue
            need = inst["w"]["st"].get("ammo")
            if need and not npc.inv.count(need) and (npc.inv.slots.count(None) < 2 or not any(q.get("k") == need for q in st["inv"])):
                continue                                  # (no rounds to be had for it, or nowhere to put them: what use is it?)
            a = WM.appeal(npc, inst, None)
            if a > 0.1 and (best is None or a - price / 1500.0 > best[0]):
                best = (a - price / 1500.0, i, price)
        if best is None:
            return False
        _, i, price = best
        inst = st["inv"].pop(i)
        if npc.inv.add(inst) is not None:
            st["inv"].insert(i, inst)
            return False
        npc.wallet = npc.wallet - price
        st["cash"] += price
        st["sold"] += 1
        self._pay_owner(st, price * 0.35)
        self._flow(tid, inst["k"], supply=-1, demand=1)
        from ..ai import handling as HD
        HD.sold(self.s.npcs, st["key"], inst, by=npc.id)
        ammo = inst["w"]["st"].get("ammo")
        if ammo:
            for j, a2 in enumerate(st["inv"]):
                if a2.get("k") == ammo:
                    n = min(a2["n"], max(1, WG.items_for(inst["w"], max(8, int(inst["w"]["st"].get("mag", 6)) * 2))))
                    cost = self.price(tid, a2) * markup * n
                    if cost <= npc.wallet:
                        part = dict(a2)
                        part["n"] = n
                        if npc.inv.add(part) is None:
                            a2["n"] -= n
                            if a2["n"] <= 0:
                                st["inv"].pop(j)
                            npc.wallet = npc.wallet - cost
                            st["cash"] += cost
                    break
        return True

    def _npc_buy_clothes(self, npc, st):
        """Someone who needs something to wear buys what covers them: garments that fit (their sex, their age), for
        slots they have nothing in, the most cover for the money first - and, if one piece isn't enough (a top and
        no trousers), a second and a third in the same visit."""
        tid = st["tid"]
        sex = getattr(npc, "sex", "u")
        age = getattr(npc, "age", 30.0)
        wearing = dict(npc.outfit or {})
        bought = 0
        for _ in range(3):
            have = C.modesty_state(wearing)
            if bought and have <= 0.2:
                break
            best = None
            for i, inst in enumerate(st["inv"]):
                if not inst["k"].startswith("cloth:"):
                    continue
                t = C.template_of(inst)
                tkey = inst["k"].split(":", 1)[1]
                if not t or t["g"] not in ("u", sex) or t["slot"] in wearing or tkey not in C.CLOTHES or not C.age_ok(tkey, age):
                    continue
                price = self.price(tid, inst) * TIER_MARKUP[min(4, st["tier"])]
                if price > npc.wallet:
                    continue
                trial = dict(wearing)
                trial[t["slot"]] = inst
                gain = have - C.modesty_state(trial)
                if gain <= 0.005 and bought:
                    continue
                score = gain * 100.0 - price * 0.05 + (t.get("warmth", 0.2) * 2.0 if gain > 0.005 else 0.0)
                if best is None or score > best[0]:
                    best = (score, i, price, t["slot"])
            if best is None:
                break
            _, i, price, slot = best
            inst = st["inv"][i]
            part = dict(inst)
            part["n"] = 1
            C.degrade_on_trade(part)
            if npc.inv.add(part) is not None:
                break
            inst["n"] -= 1
            if inst["n"] <= 0:
                st["inv"].pop(i)
            npc.wallet = npc.wallet - price
            st["cash"] += price
            st["sold"] += 1
            self._pay_owner(st, price * 0.35)
            self._flow(tid, part["k"], supply=-1, demand=1)
            wearing[slot] = part
            bought += 1
        return bought > 0

    def npc_sell(self, npc, key, slot):
        st = self.store(key)
        inst = npc.inv.slots[slot] if 0 <= slot < npc.inv.size else None
        if st is None or inst is None:
            return 0.0
        unit = self.price(st["tid"], inst) * (0.35 if st["type"] == "pawnshop" else 0.5)
        if st["cash"] < unit:
            return 0.0
        part = npc.inv.take_slot(slot, 1)
        if part["k"].startswith("cloth:"):
            C.degrade_on_trade(part)
        self._add_stock(st, part)
        st["cash"] -= unit
        npc.wallet = npc.wallet + unit
        return unit

    def produce(self, npc, anchor, dt):
        """A worker at their station turns work time into goods for their store (skill raises quality and speed)."""
        st_name = anchor.get("station")
        if not st_name:
            return None
        from ..life.persona import PROF_SKILL
        main_skill = PROF_SKILL.get(npc.profession or "", "crafting")
        acc = npc.d.setdefault("work_acc", 0.0) + dt * (0.6 + npc.skills.get(main_skill, 0.3))
        npc.d["work_acc"] = acc
        tier = anchor.get("tier", 1)
        recs = [r for r in K.for_station(st_name, tier) if r["n"] > 0 and not r["out"].startswith("note")]
        if not recs:
            return None
        r = random.choice(recs)
        if acc < r["time"] * 3:
            return None
        npc.d["work_acc"] = 0.0
        skill = r["skill"]
        npc.skills[skill] = min(1.0, npc.skills.get(skill, 0.2) + 0.003)
        key = npc.d.get("job", {}).get("key") if npc.d.get("job") else None
        st = self.store(key) if key else None
        rng = random.Random()
        if r["out"].startswith("cloth:"):
            q = int(round(clamp(3.5 - npc.skills.get(skill, 0.2) * 3 + rng.uniform(-0.5, 0.5), 1, 5)))
            inst = C.garment(r["out"].split(":", 1)[1], rng, q)
        else:
            inst = I.make(r["out"], r["n"])
            if "writes" in r["tags"]:
                inst["text"] = self.s.npcs.compose_text(npc, r["out"])
                inst["name"] = inst["text"].split("\n")[0][:48] if inst.get("text") else None
                inst["author"] = npc.name
        if st is not None:
            self._add_stock(st, inst)
            self._flow(st["tid"], inst["k"], supply=inst["n"])
        else:
            npc.inv.add(inst)
        # station upgrade when the owner has refined enough skill and the store holds the materials
        if st is not None and tier < 3 and npc.skills.get(skill, 0) > 0.45 + tier * 0.15:
            need = K.UPGRADES.get((st_name, tier + 1), {})
            counts = {}
            for s in st["inv"]:
                counts[s["k"]] = counts.get(s["k"], 0) + s["n"]
            if all(counts.get(k, 0) >= n for k, n in need.items()) or st["cash"] > 800 * tier:
                if not all(counts.get(k, 0) >= n for k, n in need.items()):
                    st["cash"] -= 600 * tier  # buys the materials
                else:
                    for k, n in need.items():
                        rem = n
                        for s in st["inv"]:
                            if s["k"] == k and rem > 0:
                                take = min(rem, s["n"])
                                s["n"] -= take
                                rem -= take
                        st["inv"] = [s for s in st["inv"] if s["n"] > 0]
                anchor["tier"] = tier + 1
                self.s.npcs.on_station_upgrade(npc, anchor, tier + 1)
        return inst

    # ------------------------------------------------------------------ stock market
    def _make_companies(self):
        rng = self.rng
        seen = set()
        comps = []
        for t in self.s.towns:
            if t["destroyed"]:
                continue
            for e in self.s.townreg.buildings.get(t["id"], []):
                big = e.get("kind") in ("bank_hq", "factory", "market_hall", "exchange", "guildhall", "warehouse_big") or \
                    (e.get("store") in ("bank", "jeweler", "brewery", "gunsmith", "machine_shop", "glassworks") and t["type"] in ("city", "metropolis", "industrial", "town"))
                if not big:
                    continue
                name = e.get("name") or ("%s %s" % (t["name"], (e.get("label") or e.get("kind") or "Company").replace("_", " ").title()))
                name = name.replace("_", " ")
                sector = SECTOR.get(e.get("store") or e.get("kind"), "trade")
                base = "".join(w[0] for w in name.upper().split() if w and w[0].isalpha())
                tick = (base + "XYZ")[:3] if len(base) < 4 else base[:4]
                k = 2
                while tick in seen:
                    tick = tick[:3] + str(k)
                    k += 1
                seen.add(tick)
                price = round(rng.uniform(8, 60) * (1.0 + t.get("wealth", 0.4)) * (3.0 if e.get("kind") == "bank_hq" else 1.0), 2)
                comps.append({"t": tick, "name": name, "town": t["id"], "sector": sector, "price": price, "shares": rng.choice([50000, 100000, 250000]),
                              "hist": [price], "earn": round(price * rng.uniform(0.03, 0.09), 3), "div": round(rng.uniform(0.0, 0.04), 3),
                              "sent": 0.0, "vol": 0.0, "building": e["key"]})
                if len(comps) >= 60:
                    break
            if len(comps) >= 60:
                break
        if not comps:
            comps.append({"t": "TRD", "name": "Trade Consortium", "town": self.s.towns[0]["id"], "sector": "trade", "price": 20.0,
                          "shares": 100000, "hist": [20.0], "earn": 1.0, "div": 0.02, "sent": 0.0, "vol": 0.0, "building": None})
        self.companies = comps

    def company(self, tick):
        for c in self.companies:
            if c["t"] == tick:
                return c
        return None

    def _features(self, c):
        h = c["hist"]
        def ret(k):
            if len(h) <= k:
                return 0.0
            return (h[-1] - h[-1 - k]) / max(1e-6, h[-1 - k])
        vol = 0.0
        if len(h) > 6:
            rs = [(h[i] - h[i - 1]) / max(1e-6, h[i - 1]) for i in range(len(h) - 6, len(h))]
            m = sum(rs) / len(rs)
            vol = math.sqrt(sum((r - m) ** 2 for r in rs) / len(rs))
        return [ret(1) * 10, ret(3) * 5, ret(6) * 3, ret(12) * 2, vol * 10, c.get("vol", 0.0), c.get("sent", 0.0), self.sentiment]

    trading = None                 # a trading session that is going on (_session)

    def market_step(self):
        """One trading session: traders act, prices move, the predictor learns."""
        for _ in self._session():
            pass

    def _session(self):
        """... a company at a time (yield): every trader there is has a view of every one of them."""
        rng = self.rng
        prosperity = {}
        for tid, st in self.s.townreg.state.items():
            prosperity[tid] = clamp(st.get("happiness", 0.5) * 0.5 + min(1.0, st.get("treasury", 0) / 5000.0) * 0.5)
        pool = [(tr["strategy"], tr.get("town"), tr["wealth"] * 0.002, tr["id"]) for tr in (self.s.npcs.trader_pool() if hasattr(self.s, "npcs") else ())]
        luck, held = rng.random, self.traders
        for c in self.companies:
            feats = self._features(c)
            pred = self.predictor.predict(feats)[0] / 10.0
            flow = 0.0
            # (what each kind of trader makes of this company, then one look of luck apiece: rng.uniform, written out - some thousands of them)
            tick, price, there = c["t"], max(1.0, c["price"]), 1.0 if prosperity.get(c["town"], 0.5) > 0.55 else 0.0
            view = {"momentum": feats[0] + feats[1] * 0.5, "value": (c["earn"] * 15 - c["price"]) / price, "analyst": pred * 20,
                    "panic": min(0.0, feats[0] * 2 + self.sentiment)}
            for strat, town, stake, tid in pool:
                sig = view.get(strat)
                if sig is None:
                    sig = (there if town == c["town"] else 0.0) if strat == "insider" else rng.uniform(-1, 1)
                sig += -0.3 + (0.3 - -0.3) * luck()
                if sig > 0.2 or sig < -0.2:
                    size = stake if sig > 0 else -stake
                    flow += size
                    pos = held.get(tid)
                    if pos is None:
                        pos = held[tid] = {}
                    pos[tick] = pos.get(tick, 0.0) + size / price
            fundamentals = (prosperity.get(c["town"], 0.5) - 0.5) * 0.004 + (c["earn"] * 12 / max(1.0, c["price"]) - 1.0) * 0.002
            noise = rng.gauss(0, 0.012)
            impact = flow / max(1.0, c["price"] * c["shares"] * 0.0004)
            shock = c.get("sent", 0.0) * 0.02
            r = clamp(fundamentals + noise + impact * 0.05 + shock + self.sentiment * 0.003, -0.25, 0.25)
            old = c["price"]
            c["price"] = round(max(0.25, old * (1 + r)), 3)
            c["vol"] = round(clamp(abs(flow) / 50.0), 3)
            c["sent"] *= 0.8
            c["hist"].append(c["price"])
            if len(c["hist"]) > 240:
                c["hist"] = c["hist"][-240:]
            c["earn"] = round(max(0.01, c["earn"] * (1 + (prosperity.get(c["town"], 0.5) - 0.5) * 0.01 + rng.gauss(0, 0.005))), 4)
            # learn: features before the move -> realised return
            self.predictor.learn(feats, [r * 10])
            yield
        self.sentiment *= 0.95

    def dividends(self):
        p = self.s.player
        paid = 0.0
        for tick, sh in list(p.stocks.items()):
            c = self.company(tick)
            if c and sh > 0:
                d = c["price"] * c["div"] / 12.0 * sh
                paid += d
        if paid > 0:
            p.wallet = round(p.wallet + paid, 2)
            self.s.notify("money", "Dividends paid: %.2f" % paid)

    def trade_stock(self, tick, n, buy=True):
        p = self.s.player
        c = self.company(tick)
        if not c or n <= 0:
            return False, "Unknown company."
        cost = round(c["price"] * n * 1.01, 2)
        if buy:
            if p.wallet < cost:
                return False, "Not enough money (%.2f)." % cost
            p.wallet = round(p.wallet - cost, 2)
            p.stocks[tick] = p.stocks.get(tick, 0) + n
            c["sent"] += min(0.5, n / 500.0)
            return True, "Bought %d %s at %.2f." % (n, tick, c["price"])
        have = p.stocks.get(tick, 0)
        if have < n:
            return False, "You only hold %d." % have
        gain = round(c["price"] * n * 0.99, 2)
        p.stocks[tick] = have - n
        if p.stocks[tick] <= 0:
            del p.stocks[tick]
        p.wallet = round(p.wallet + gain, 2)
        c["sent"] -= min(0.5, n / 500.0)
        return True, "Sold %d %s for %.2f." % (n, tick, gain)

    def shock(self, sector=None, town=None, amount=-0.5, text=None):
        for c in self.companies:
            if (sector is None or c["sector"] == sector) and (town is None or c["town"] == town):
                c["sent"] += amount
        if text:
            self.events.append({"t": self.s.clock.t, "text": text, "amount": amount})
            self.sentiment = clamp(self.sentiment + amount * 0.3, -1, 1)

    def market_view(self):
        p = self.s.player
        port = []
        total = 0.0
        for tick, sh in p.stocks.items():
            c = self.company(tick)
            if c:
                v = c["price"] * sh
                total += v
                port.append({"t": tick, "shares": sh, "value": round(v, 2)})
        tname = lambda tid: (self.s.town_by_id.get(tid) or {}).get("name", tid)
        return {"companies": [{"t": c["t"], "name": c["name"].replace("_", " "), "sector": c["sector"], "price": c["price"], "hist": c["hist"][-120:],
                               "town": tname(c["town"]), "div": c["div"], "earn": c["earn"]} for c in self.companies],
                "portfolio": port, "value": round(total, 2), "wallet": p.wallet, "events": self.events[-12:],
                "predictor": self.predictor.summary(), "sentiment": round(self.sentiment, 3)}

    # ------------------------------------------------------------------ loop & protocol
    def step(self, dt):
        self.timer += dt
        self.market_timer += dt
        if self.trading is not None and next(self.trading, self) is self:
            self.trading = None
        if self.market_timer >= 15.0:
            self.market_timer = 0.0
            if TURNS.few(dt):
                for _ in self.trading or ():
                    pass
                self.trading = self._session()
            else:
                self.market_step()
            if self.s.clock.time_of_day < 0.01:
                self.dividends()
        if self.timer >= 30.0:
            self.timer = 0.0
            # markets relax toward balance; stores near the player restock slowly
            for tid, m in self.markets.items():
                for e in m.values():
                    e["s"] += (10.0 - e["s"]) * 0.05
                    e["d"] += (10.0 - e["d"]) * 0.05
            for st in list(self.stores.values()):
                if self.s.clock.t - st.get("restock_t", 0) > 900:
                    self._restock(st)

    def on_message(self, conn, msg):
        t = msg.get("t")
        if t == "shop_open":
            view = self.store_view(msg.get("key"))
            self.s.send(conn, {"t": "shop", "view": view})
            if view is not None and not view.get("refuse"):
                from ..ai import handling as HD
                HD.pitch(self.s.npcs, msg.get("key"))      # (whoever sells such things takes one down to show you)
            return True
        if t == "shop_buy":
            st, i = self.store(msg.get("key")), int(msg.get("i", -1))
            it = dict(st["inv"][i]) if st is not None and 0 <= i < len(st["inv"]) and st["inv"][i].get("w") else None
            ok, text = self.player_buy(msg.get("key"), i, int(msg.get("n", 1)))
            if ok and it is not None:
                from ..ai import handling as HD
                HD.sold(self.s.npcs, msg.get("key"), it)   # (whoever is behind the counter hands it over)
            self.s.send(conn, {"t": "shop", "view": self.store_view(msg.get("key")), "msg": text, "ok": ok})
            self.s.push_inventory(conn)
            return True
        if t == "shop_sell":
            ok, text = self.player_sell(msg.get("key"), int(msg.get("slot", -1)), int(msg.get("n", 1)))
            self.s.send(conn, {"t": "shop", "view": self.store_view(msg.get("key")), "msg": text, "ok": ok})
            self.s.push_inventory(conn)
            return True
        if t == "market_open":
            self.s.send(conn, {"t": "market", "view": self.market_view()})
            return True
        if t in ("stock_buy", "stock_sell"):
            ok, text = self.trade_stock(msg.get("tick"), int(msg.get("n", 0)), buy=t == "stock_buy")
            self.s.send(conn, {"t": "market", "view": self.market_view(), "msg": text, "ok": ok})
            return True
        if t == "donate":
            tid = msg.get("town")
            slot = int(msg.get("slot", -1))
            p = self.s.player
            inst = p.inv.slots[slot] if 0 <= slot < p.inv.size else None
            if inst and tid:
                n = int(msg.get("n", inst["n"]))
                part = p.inv.take_slot(slot, n)
                res = self._resource_class(part["k"]) or "goods"
                val = (C.value_of(part) if part["k"].startswith("cloth:") else I.value_of(part)) * part["n"]
                gain = self.s.townreg.donate(tid, res, val, by="player")
                p.intimacy[tid] = min(100.0, p.intimacy.get(tid, 0.0) + val * 0.12)
                p.add_rep([tid, (self.s.town_by_id.get(tid) or {}).get("civ")], val * 0.05, "benefactor", 0.05)
                self.s.send(conn, {"t": "notify", "kind": "town", "text": "You gave %s to the town (+%.1f development)." % (I.name_of(part), gain)})
                self.s.push_inventory(conn)
            return True
        return False

    def http_get(self, path, q):
        if path == "market":
            return 200, self.market_view(), "json"
        if path == "store":
            return 200, self.store_view(q.get("key")) or {"error": "no store"}, "json"
        return None
