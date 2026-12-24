"""The catalogue of base structures (generation 3).

Every archetype is a kind of building every people can raise in its own design language (style.py), plus a few that
belong to one people.  Store archetypes carry the store id of city_engine.STORES, so their profession blocks, goods and
workers are exactly what the economy and the people already know; civic archetypes use the stations that give them
their staff (a guard station's guard post, a hall's land registry, a clinic's medical station ...).

catalogue_for(culture) lists what a people builds (at least 80 for every people - tests/test_structures_g3.py checks it);
ARCHETYPES holds them all by id; default_for(kind, store) maps a legacy building kind (and store) onto an archetype for specs
that name no archetype.
"""
from .archetype import Archetype as A

ALL = ("hearth", "iron", "sun", "frost", "verdant", "aurelian", "meridian", "ashen", "stone", "neo", "elder")
CIVILISED = tuple(c for c in ALL if c != "ashen")

_LIST = []


def _a(*args, **kw):
    a = A(*args, **kw)
    _LIST.append(a)
    return a


R_HOME_1 = {0: ["living", "kitchen"], 1: ["bedroom", "bedroom", "bath"], "up": ["bedroom", "bath"]}

# =============================================================================================================== homes
_a("shack", "Shack", "shack", "home", rooms={0: ["cottage"]}, massing=("rect", "L"), floors=(1, 1), size=((5, 7), (5, 7)),
   min_size=(5, 5), districts=("slum", "poor"), residents=(1, 2), labels={"ashen": "Scrap Shanty", "verdant": "Reed Hut",
                                                                        "frost": "Turf Hut", "neo": "Nagaya Room"})
_a("hovel_row", "Lean-to Cottage", "shack", "home", rooms={0: ["cottage", "storage"]}, massing=("L", "rect"), floors=(1, 1),
   size=((7, 9), (6, 8)), min_size=(6, 6), districts=("slum", "poor"), residents=(1, 3), labels={"ashen": "Salvage Hut"})
_a("cottage", "Cottage", "house", "home", rooms={0: ["living", "bedroom"]}, massing=("L", "rect", "T"), floors=(1, 1),
   size=((7, 10), (7, 9)), min_size=(5, 5), districts=("residential", "poor", "farm"), residents=(1, 3),
   labels={"frost": "Log Cottage", "verdant": "Garden Hut", "sun": "Adobe Cottage", "neo": "Minka"})
_a("bungalow", "Bungalow", "house", "home", rooms={0: ["living", "kitchen", "bedroom", "bath"]}, massing=("L", "T", "rect"),
   floors=(1, 1), size=((11, 14), (8, 10)), min_size=(9, 8), districts=("residential",), residents=(2, 4),
   labels={"verdant": "Veranda House", "sun": "Patio House"})
_a("townhouse", "Townhouse", "house", "home", rooms={0: ["living", "kitchen"], 1: ["bedroom", "bath"], 2: ["bedroom", "bedroom"]},
   massing=("rect", "Tb"), floors=(2, 3), size=((6, 8), (10, 13)), min_size=(6, 9), districts=("residential", "commercial"),
   residents=(2, 4), labels={"neo": "Machiya", "iron": "Terrace House", "meridian": "Brownstone", "aurelian": "Domus"})
_a("rowhouse", "Row House", "house", "home", rooms={0: ["living", "kitchen", "dining"], 1: ["bedroom", "bedroom", "bath"]},
   massing=("rect", "Tb"), floors=(2, 3), size=((9, 12), (8, 10)), min_size=(8, 8), districts=("residential", "poor"),
   residents=(3, 5), labels={"iron": "Workers' Terrace", "meridian": "Row Homes"})
_a("family_house", "Family House", "house", "home", rooms=R_HOME_1, massing=("L", "T", "rect", "Tb"), floors=(1, 2),
   size=((9, 12), (8, 11)), min_size=(7, 7), districts=("residential",), residents=(2, 5),
   labels={"frost": "Hall House", "neo": "Townhome", "elder": "Remnant House"})
_a("split_house", "Split House", "house", "home", rooms={0: ["living", "kitchen", "storage"], 1: ["bedroom", "bath", "bedroom"]},
   massing=("L", "Tb", "T"), floors=(2, 2), size=((10, 13), (10, 12)), min_size=(9, 10), districts=("residential",),
   residents=(3, 5))
_a("villa", "Villa", "house", "home", rooms={0: ["hall", "dining", "kitchen"], 1: ["bedroom", "bedroom", "bath"]},
   massing=("T", "L", "U"), floors=(2, 2), size=((13, 17), (11, 14)), min_size=(11, 11), districts=("rich", "noble"),
   residents=(3, 5), features=("flower_boxes",), labels={"aurelian": "Villa Suburbana", "meridian": "Modern Villa",
                                                        "neo": "Garden Residence", "sun": "Garden Villa"})
_a("manor", "Manor House", "manor", "home", store="manor_office", rooms={0: ["hall", "dining", "kitchen", "office"],
                                                                       1: ["bedroom", "bedroom", "bath", "bedroom"]},
   massing=("U", "court", "T"), floors=(2, 3), size=((15, 19), (13, 17)), min_size=(13, 12), districts=("noble", "rich"),
   residents=(3, 6), features=("chimney", "banners"), labels={"frost": "Jarl's Steading", "stone": "Thane's Hold",
                                                            "neo": "Daimyo Residence", "elder": "Remnant Estate"})
_a("courtyard_house", "Courtyard House", "house", "home", rooms={0: ["living", "kitchen", "dining", "bedroom"],
                                                                  1: ["bedroom", "bath", "bedroom", "bedroom"]},
   massing=("court", "U"), floors=(1, 2), size=((15, 17), (15, 17)), min_size=(15, 15), districts=("residential", "rich"),
   residents=(3, 6), labels={"sun": "Riad", "aurelian": "Atrium House", "neo": "Courtyard Machiya", "elder": "Cloister House",
                            "stone": "Hall Court"})
_a("farmhouse", "Farmhouse", "farmhouse", "home", rooms={0: ["kitchen", "living", "barn"], 1: ["bedroom", "bedroom"]},
   massing=("L", "Tb", "rect"), floors=(1, 2), size=((11, 14), (10, 13)), min_size=(9, 9), districts=("farm",),
   residents=(2, 5), features=("chimney",), labels={"frost": "Steading", "verdant": "Plantation House", "sun": "Oasis Farm"})
_a("longhouse", "Longhouse", "house", "home", rooms={0: ["hall", "cottage", "storage"]}, massing=("rect",), floors=(1, 1),
   tall=True, size=((7, 9), (13, 17)), min_size=(7, 13), districts=("residential", "farm"), residents=(3, 6),
   labels={"frost": "Longhouse", "verdant": "Clan Longhouse", "stone": "Kin Hall"}, weight=0.6)
_a("tower_house", "Tower House", "house", "home", rooms={0: ["living", "storage"], 1: ["kitchen", "bedroom"], 2: ["bedroom", "bath"]},
   massing=("rect",), floors=(3, 3), size=((8, 9), (8, 9)), min_size=(8, 8), districts=("residential", "rich"), residents=(2, 4),
   features=("crenellation",), labels={"stone": "Stone Tower House", "frost": "Peel Tower", "hearth": "Bastle House"}, weight=0.5)
_a("round_house", "Round House", "house", "home", rooms={0: ["living", "bedroom"]}, massing=("round", "octagon"), floors=(1, 1),
   size=((9, 11), (9, 11)), min_size=(9, 9), districts=("residential", "poor", "farm"), residents=(2, 4),
   labels={"verdant": "Round Hut", "ashen": "Dome Hut", "frost": "Round Hall", "elder": "Rotunda House"}, weight=0.6)
_a("octagon_house", "Octagon House", "house", "home", rooms={0: ["living", "kitchen"], 1: ["bedroom", "bath"]},
   massing=("octagon",), floors=(2, 2), size=((11, 13), (11, 13)), min_size=(11, 11), districts=("residential", "rich"),
   residents=(2, 4), labels={"elder": "Star House", "verdant": "Canopy House"}, weight=0.5)
_a("tenement", "Tenement", "house", "home", rooms={0: ["living", "kitchen", "storage"], 1: ["bedroom", "bedroom"], 2: ["bedroom", "bedroom"]},
   massing=("rect", "Tb"), floors=(3, 4), size=((8, 11), (10, 12)), min_size=(8, 10), districts=("poor", "slum", "industrial"),
   residents=(4, 6), labels={"iron": "Tenement", "meridian": "Walk-up", "neo": "Danchi Block", "ashen": "Stacked Shanty"})
_a("terrace_villa", "Terrace House", "house", "home", rooms={0: ["living", "kitchen", "dining"], 1: ["bedroom", "bath"],
                                                            2: ["bedroom", "lounge"]},
   massing=("setback",), floors=(3, 3), size=((11, 13), (11, 13)), min_size=(11, 11), districts=("rich", "residential"),
   residents=(3, 5), tech=(0.45, 1.0), labels={"meridian": "Terraced Residence", "elder": "Stepped House",
                                              "sun": "Stepped Kasbah"})
_a("noble_palace", "Palace", "palace", "home", store="manor_office",
   rooms={0: ["throne", "ballroom", "dining", "kitchen"], 1: ["suite", "suite", "office", "bath"], 2: ["suite", "library", "bath"]},
   massing=("court", "U", "cross"), floors=(2, 3), size=((21, 25), (19, 23)), min_size=(19, 17), districts=("noble", "civic"),
   residents=(4, 7), features=("banners", "chimney"), labels={"frost": "Jarl's Great Hall", "neo": "Castle Keep",
                                                            "stone": "Thane's Palace", "elder": "Hall of the Remnant",
                                                            "sun": "Sultanate Palace", "aurelian": "Palatium"}, weight=0.4)
_a("dormitory_house", "Boarding House", "house", "home", rooms={0: ["living", "kitchen", "dormitory"], 1: ["dormitory", "bath"]},
   massing=("L", "rect", "Tb"), floors=(2, 2), size=((11, 13), (9, 11)), min_size=(9, 9), districts=("poor", "residential"),
   residents=(4, 6), labels={"neo": "Share House", "meridian": "Co-living House"})

# =============================================================================================================== shops
_RS = {0: ["showroom", "storage"], 1: ["bedroom", "living"], "up": ["bedroom", "bath"]}
_a("general_store", "General Store", "shop", "shop", store="general_store", rooms=_RS, massing=("rect", "L", "Tb"),
   floors=(1, 2), size=((8, 11), (8, 11)), min_size=(7, 7), districts=("commercial",), labels={"meridian": "Grocery",
                                                                                              "ashen": "Trade Post"})
_a("trading_post", "Trading Post", "shop", "shop", store="general_store", rooms={0: ["market", "storage"], 1: ["bedroom"]},
   massing=("L", "rect"), floors=(1, 1), size=((10, 13), (9, 11)), min_size=(9, 8), districts=("commercial", "poor"),
   labels={"frost": "Fur Trading Post", "ashen": "Barter Post", "verdant": "River Market"}, weight=0.6)
_a("supermarket", "Market Hall Store", "shop", "shop", store="general_store", rooms={0: ["market", "showroom", "storage"]},
   massing=("rect", "L"), floors=(1, 1), tall=True, size=((13, 17), (11, 14)), min_size=(12, 10), districts=("commercial", "residential"),
   tech=(0.55, 1.0), labels={"meridian": "Supermarket", "neo": "Depachika Market"}, features=("skylights",))
_a("bakery", "Bakery", "shop", "shop", store="bakery", rooms={0: ["showroom", "kitchen_pro"], 1: ["bedroom", "living"]},
   massing=("rect", "L", "Tb"), floors=(1, 2), size=((8, 11), (8, 11)), min_size=(7, 7), districts=("commercial", "residential"),
   features=("awning", "chimney"), labels={"neo": "Pan-ya", "sun": "Bread Oven"})
_a("butchery", "Butchery", "shop", "shop", store="butchery", rooms={0: ["showroom", "pantry"], 1: ["bedroom", "living"]},
   massing=("rect", "Tb"), floors=(1, 2), size=((8, 10), (8, 11)), min_size=(7, 7), districts=("commercial",))
_a("greengrocer", "Greengrocer", "shop", "shop", store="greengrocer", rooms={0: ["showroom", "storage"], 1: ["bedroom"]},
   massing=("rect", "L"), floors=(1, 2), size=((8, 10), (8, 10)), min_size=(7, 7), districts=("commercial", "residential"),
   features=("awning",), labels={"neo": "Yaoya"})
_a("fish_market", "Fish Market", "shop", "shop", store="fish_market", rooms={0: ["market", "pantry"]}, massing=("rect", "Tb"),
   floors=(1, 1), tall=True, size=((10, 13), (9, 12)), min_size=(9, 8), districts=("commercial",), labels={"neo": "Fish Hall"})
_a("creamery", "Creamery", "shop", "shop", store="creamery", rooms={0: ["showroom", "pantry"], 1: ["bedroom"]},
   massing=("rect", "L"), floors=(1, 2), size=((8, 10), (8, 10)), min_size=(7, 7), districts=("commercial", "farm"))
_a("restaurant", "Restaurant", "shop", "shop", store="eatery", rooms={0: ["restaurant", "kitchen_pro"], 1: ["bedroom", "living"]},
   massing=("rect", "L", "T"), floors=(1, 2), size=((10, 13), (9, 12)), min_size=(9, 8), districts=("commercial",),
   features=("awning",), labels={"neo": "Izakaya", "sun": "Grill House", "aurelian": "Taberna", "meridian": "Bistro",
                                 "frost": "Mead Kitchen"})
_a("banquet_hall", "Banquet Hall", "shop", "shop", store="eatery", rooms={0: ["restaurant", "kitchen_pro"], 1: ["ballroom", "storage"]},
   massing=("T", "rect", "Tb"), floors=(2, 2), size=((13, 17), (12, 15)), min_size=(12, 11), districts=("commercial", "rich"),
   labels={"neo": "Grand Banquet House", "elder": "Feast Hall", "frost": "Mead Hall"}, weight=0.6)
_a("noodle_bar", "Noodle Bar", "noodle", "shop", store="noodle_bar", rooms={0: ["noodle"], 1: ["bedroom", "living"]},
   massing=("rect", "Tb"), floors=(1, 2), size=((7, 10), (8, 10)), min_size=(7, 7), districts=("commercial",),
   labels={"neo": "Ramen-ya"})
_a("cafe", "Coffee House", "cafe", "shop", store="coffee_shop", rooms={0: ["cafe"], 1: ["bedroom", "living", "bath"]},
   massing=("rect", "L"), floors=(1, 2), size=((8, 12), (8, 11)), min_size=(8, 7), districts=("commercial",), tech=(0.3, 1.0),
   labels={"neo": "Kissaten", "meridian": "Café"})
_a("tea_house", "Tea House", "cafe", "shop", store="coffee_shop", rooms={0: ["cafe", "lounge"], 1: ["bedroom"]},
   massing=("L", "rect", "T"), floors=(1, 1), size=((10, 12), (9, 11)), min_size=(9, 9), districts=("commercial", "rich"),
   tech=(0.0, 1.0), labels={"neo": "Chaya", "elder": "Jade Tea House", "sun": "Tea Pavilion"}, weight=0.7)
_a("tavern", "Tavern", "tavern", "shop", store="tavern", rooms={0: ["taproom", "kitchen"], 1: ["inn", "inn", "bedroom"]},
   massing=("L", "rect", "Tb"), floors=(2, 2), size=((10, 14), (10, 13)), min_size=(9, 8), districts=("commercial", "poor"),
   inn_beds=4, features=("sign",), labels={"frost": "Mead House", "neo": "Sake Bar", "meridian": "Pub", "ashen": "Grog Hole"})
_a("inn", "Inn", "tavern", "shop", store="tavern", rooms={0: ["taproom", "kitchen"], 1: ["inn", "inn", "inn"], 2: ["inn", "inn"]},
   massing=("L", "U", "T"), floors=(2, 3), size=((13, 16), (12, 15)), min_size=(11, 11), districts=("commercial",), inn_beds=6,
   labels={"neo": "Ryokan", "sun": "Caravanserai", "meridian": "Hostel"})
_a("hotel", "Grand Hotel", "tavern", "shop", store="tavern", rooms={0: ["lobby", "restaurant", "kitchen_pro"], "up": ["guest", "guest", "guest"]},
   massing=("U", "T", "L", "setback"), floors=(3, 5), size=((15, 19), (13, 16)), min_size=(13, 11), districts=("commercial", "rich"),
   tech=(0.45, 1.0), inn_beds=8, features=("banners",), labels={"neo": "Business Hotel", "meridian": "Hotel"})
_a("capsule_hotel", "Capsule Hotel", "tavern", "shop", store="tavern", rooms={0: ["lobby", "taproom"], "up": ["capsules", "capsules"]},
   massing=("rect", "Tb"), floors=(3, 4), size=((9, 11), (10, 12)), min_size=(9, 10), districts=("commercial",),
   tech=(0.7, 1.0), inn_beds=6, cultures=("neo", "meridian", "elder"), labels={"neo": "Capsule Hotel"})
_a("clothier", "Clothier", "shop", "shop", store="clothier", rooms={0: ["showroom", "workshop"], 1: ["bedroom", "living"]},
   massing=("rect", "L"), floors=(1, 2), size=((8, 11), (8, 10)), min_size=(7, 7), districts=("commercial",),
   labels={"neo": "Gofuku-ya", "meridian": "Tailor"})
_a("boutique", "Boutique", "shop", "shop", store="boutique", rooms={0: ["showroom", "salon"], 1: ["bedroom", "living"]},
   massing=("rect", "L", "T"), floors=(1, 2), size=((8, 11), (8, 10)), min_size=(7, 7), districts=("rich", "commercial"),
   features=("awning",))
_a("department_store", "Department Store", "shop", "shop", store="boutique",
   rooms={0: ["showroom", "showroom"], 1: ["showroom", "lounge"], "up": ["showroom", "storage"]},
   massing=("rect", "L", "T", "setback"), floors=(3, 4), size=((15, 19), (13, 16)), min_size=(13, 12), districts=("commercial",),
   tech=(0.5, 1.0), features=("banners",), labels={"neo": "Depato", "meridian": "Department Store"}, weight=0.6)
_a("jeweler", "Jeweller", "shop", "shop", store="jeweler", rooms={0: ["showroom", "vault"], 1: ["bedroom", "living"]},
   massing=("rect", "L"), floors=(1, 2), size=((7, 10), (8, 10)), min_size=(7, 7), districts=("rich", "commercial"))
_a("apothecary", "Apothecary", "shop", "shop", store="apothecary", rooms={0: ["showroom", "lab"], 1: ["bedroom", "living"]},
   massing=("rect", "Tb", "L"), floors=(1, 2), size=((8, 10), (8, 10)), min_size=(7, 7), districts=("commercial",),
   labels={"meridian": "Pharmacy", "neo": "Kusuri-ya", "elder": "Herbalist's Hall"})
_a("florist", "Florist", "shop", "shop", store="florist", rooms={0: ["showroom", "greenhouse"], 1: ["bedroom"]},
   massing=("L", "rect"), floors=(1, 2), size=((8, 10), (8, 10)), min_size=(7, 7), districts=("rich", "commercial"),
   features=("flower_boxes",))
_a("greenhouse", "Glasshouse", "shop", "shop", store="seed_store", rooms={0: ["greenhouse", "showroom"]},
   massing=("rect", "Tb", "octagon"), floors=(1, 1), tall=True, size=((10, 13), (9, 12)), min_size=(9, 8),
   districts=("farm", "rich", "residential"), tech=(0.35, 1.0), labels={"meridian": "Hydroponic Farm", "elder": "Jade Conservatory"},
   tags=("glasshouse",))
_a("barbershop", "Barbershop", "shop", "shop", store="barbershop", rooms={0: ["salon"], 1: ["bedroom", "living"]},
   massing=("rect",), floors=(1, 2), size=((7, 9), (8, 10)), min_size=(7, 7), districts=("commercial", "poor"),
   labels={"meridian": "Salon", "neo": "Tokoya"})
_a("bathhouse", "Bathhouse", "shop", "shop", store="barbershop", rooms={0: ["baths", "salon", "storage"]},
   massing=("court", "T", "cross", "U"), floors=(1, 1), size=((13, 17), (13, 16)), min_size=(13, 12), districts=("commercial", "residential"),
   labels={"neo": "Sento", "aurelian": "Thermae", "sun": "Steam Baths", "frost": "Sauna Hall", "elder": "Bathing Hall"})
_a("pawnshop", "Pawnshop", "shop", "shop", store="pawnshop", rooms={0: ["showroom", "vault"], 1: ["bedroom"]},
   massing=("rect",), floors=(1, 2), size=((7, 9), (8, 10)), min_size=(7, 7), districts=("poor", "slum"),
   labels={"ashen": "Salvage Broker"})
_a("convenience_store", "Convenience Store", "konbini", "shop", store="convenience_store", rooms={0: ["konbini", "storage"], 1: ["bedroom", "living"]},
   massing=("rect", "L"), floors=(1, 2), size=((8, 11), (8, 10)), min_size=(7, 7), districts=("residential", "commercial"),
   tech=(0.7, 1.0), labels={"neo": "Konbini"})
_a("arcade", "Arcade", "arcade", "shop", store="arcade", rooms={0: ["arcade"], 1: ["office", "storage"]}, massing=("rect", "L"),
   floors=(2, 2), size=((9, 13), (9, 12)), min_size=(8, 8), districts=("commercial",), tech=(0.75, 1.0),
   labels={"neo": "Game Center"})
_a("nightclub", "Nightclub", "tavern", "shop", store="tavern", rooms={0: ["lounge", "taproom"], 1: ["lounge", "inn"]},
   massing=("rect", "L"), floors=(2, 2), size=((11, 14), (10, 13)), min_size=(10, 9), districts=("commercial",),
   tech=(0.6, 1.0), inn_beds=2, labels={"neo": "Neon Club", "meridian": "Club"}, weight=0.5)
_a("theatre", "Theatre", "music_hall", "shop", store="music_hall", rooms={0: ["stage_hall"]}, massing=("T", "Tb", "rect"),
   floors=(1, 1), tall=True, size=((11, 15), (13, 17)), min_size=(11, 13), districts=("commercial", "civic"),
   features=("banners",), labels={"neo": "Kabuki Hall", "aurelian": "Odeon", "frost": "Skald Hall", "meridian": "Playhouse"})
_a("cinema", "Picture House", "music_hall", "shop", store="music_hall", rooms={0: ["lobby", "cinema"]}, massing=("T", "rect", "Tb"),
   floors=(1, 1), tall=True, size=((11, 14), (12, 16)), min_size=(11, 12), districts=("commercial",), tech=(0.6, 1.0),
   labels={"meridian": "Cinema", "neo": "Eigakan"}, weight=0.6)
_a("bank", "Bank", "bank", "civic", store="bank", rooms={0: ["banking", "vault"], 1: ["office", "office"]},
   massing=("T", "U", "rect"), floors=(2, 2), size=((10, 13), (10, 12)), min_size=(9, 9), districts=("civic", "commercial"),
   tech=(0.4, 1.0), features=("portico",), labels={"neo": "Ginko", "ashen": "Vault House"})
_a("exchange", "Exchange", "exchange", "civic", store="exchange", rooms={0: ["trading"], 1: ["office", "boardroom"]},
   massing=("T", "rect", "U"), floors=(2, 3), size=((12, 15), (11, 13)), min_size=(11, 10), districts=("civic", "commercial"),
   tech=(0.6, 1.0), features=("portico", "clock"), labels={"meridian": "Stock Exchange", "neo": "Torihikijo"})
_a("seed_store", "Seed Store", "shop", "shop", store="seed_store", rooms={0: ["showroom", "storage"], 1: ["bedroom"]},
   massing=("rect", "L"), floors=(1, 1), size=((8, 10), (8, 10)), min_size=(7, 7), districts=("farm", "commercial"))
_a("gunsmith", "Gunsmith", "shop", "shop", store="gunsmith", rooms={0: ["showroom", "workshop"], 1: ["bedroom"]},
   massing=("rect",), floors=(1, 2), size=((8, 10), (8, 10)), min_size=(7, 7), districts=("poor", "commercial"), tech=(0.55, 1.0))
_a("post_office", "Post Office", "shop", "civic", store="general_store", rooms={0: ["mailroom", "storage"], 1: ["office", "archive"]},
   massing=("T", "rect", "L"), floors=(1, 2), size=((10, 13), (9, 11)), min_size=(9, 8), districts=("civic", "commercial"),
   tech=(0.35, 1.0), features=("clock",), labels={"neo": "Yubinkyoku", "frost": "Courier House", "elder": "Message Hall"})
_a("rail_station", "Railway Station", "shop", "civic", store="convenience_store", stations=["konbini_counter"],
   rooms={0: ["platform", "waiting", "konbini"]}, massing=("T", "cross", "rect"), floors=(1, 1), tall=True,
   size=((15, 19), (11, 14)), min_size=(13, 10), districts=("commercial", "civic"), tech=(0.7, 1.0), features=("clock",),
   labels={"neo": "Eki", "meridian": "Metro Station", "elder": "Skyrail Station"}, weight=0.5)
_a("coach_station", "Coaching House", "tavern", "civic", store="tavern", rooms={0: ["waiting", "taproom", "kitchen"], 1: ["inn", "inn"]},
   massing=("L", "U", "T"), floors=(2, 2), size=((13, 16), (11, 14)), min_size=(11, 10), districts=("commercial",),
   tech=(0.0, 0.7), inn_beds=4, labels={"sun": "Caravan Stop", "frost": "Sledge House"}, weight=0.6)

# =============================================================================================================== crafts
_RC = {0: ["workshop", "storage"], 1: ["bedroom", "living"], "up": ["bedroom", "storage"]}
for _sid, _lab, _extra in [("smithy", "Smithy", {"features": ("chimney",), "labels": {"neo": "Kaji-ba", "frost": "Forge", "stone": "Deep Forge"}}),
                           ("carpentry", "Carpentry", {"labels": {"neo": "Daiku Workshop"}}),
                           ("weavery", "Weavery", {"labels": {"sun": "Carpet Weavers", "neo": "Orimono-ya"}}),
                           ("tannery", "Tannery", {"labels": {"frost": "Hide House"}}),
                           ("pottery", "Pottery", {"features": ("chimney",), "labels": {"neo": "Kiln House", "sun": "Potters' Court"}}),
                           ("glassworks", "Glassworks", {"features": ("chimney",), "tech": (0.35, 1.0)}),
                           ("brewery", "Brewery", {"labels": {"neo": "Sake Brewery", "frost": "Mead Hall Brewery"}}),
                           ("chandlery", "Chandlery", {}), ("dyeworks", "Dyeworks", {}),
                           ("masonry", "Masonry", {"labels": {"stone": "Stonecutters' Hall"}}),
                           ("machine_shop", "Machine Shop", {"tech": (0.6, 1.0)}),
                           ("print_shop", "Print Shop", {"tech": (0.5, 1.0)}),
                           ("armory", "Armoury", {"labels": {"stone": "Armourers' Hall"}}),
                           ("bowyer", "Bowyer", {"tech": (0.0, 0.8)}),
                           ("apiary", "Apiary", {"labels": {"verdant": "Honey House"}}),
                           ("hunting_lodge", "Hunting Lodge", {"labels": {"frost": "Trapper's Lodge", "verdant": "Hunters' Hut"}}),
                           ("lumber_yard", "Sawmill", {"labels": {"frost": "Timber Mill"}}),
                           ("scriptorium", "Scriptorium", {"tech": (0.0, 0.75)})]:
    kw = dict(rooms=_RC, massing=("L", "rect", "Tb"), floors=(1, 2), size=((8, 12), (8, 11)), min_size=(7, 7),
              districts=("craft", "industrial", "residential"))
    kw.update(_extra)
    _a(_sid, _lab, "workshop", "craft", store=_sid, **kw)
_a("builders_guild", "Builders' Guild", "guildhall", "civic", store="builders_guild", rooms={0: ["guild", "storage"], 1: ["office", "bedroom"]},
   massing=("L", "T", "rect"), floors=(2, 2), size=((11, 14), (10, 12)), min_size=(10, 9), districts=("craft", "commercial"),
   features=("banners",), labels={"stone": "Masons' Lodge", "neo": "Carpenters' Guild"})
_a("explorers_lodge", "Explorers' Lodge", "lodge", "civic", store="explorers_lodge", rooms={0: ["lodge_hall", "storage"], 1: ["bunks", "bunks"]},
   massing=("L", "T", "rect", "Tb"), floors=(2, 2), size=((10, 13), (9, 12)), min_size=(9, 9), districts=("outskirts", "commercial"),
   residents=(1, 3), features=("banners",), labels={"frost": "Wayfarers' Hall", "neo": "Tanken Guild", "elder": "Seekers' House"})
_a("wool_farm", "Wool Barn", "barn", "craft", store="wool_farm", rooms={0: ["barn"]}, massing=("rect", "L"), floors=(1, 1), tall=True,
   size=((9, 13), (11, 14)), min_size=(9, 9), districts=("farm",))
_a("stables", "Stables", "stables", "craft", store="stables", rooms={0: ["barn", "storage"]}, massing=("L", "U", "rect"), floors=(1, 1),
   tall=True, size=((11, 15), (9, 13)), min_size=(9, 8), districts=("outskirts", "farm"), tech=(0.0, 0.8))
_a("barn", "Barn", "barn", "craft", rooms={0: ["barn"]}, massing=("rect", "L"), floors=(1, 1), tall=True, size=((9, 13), (11, 14)),
   min_size=(9, 9), districts=("farm",), residents=0)
_a("granary", "Granary", "warehouse", "industry", rooms={0: ["warehouse"]}, massing=("round", "octagon", "rect"), floors=(1, 1),
   tall=True, size=((9, 11), (9, 11)), min_size=(9, 9), districts=("farm", "industrial"), residents=0,
   labels={"sun": "Grain Tower", "meridian": "Silo"}, weight=0.6)

# =============================================================================================================== industry
_a("warehouse", "Warehouse", "warehouse", "industry", rooms={0: ["warehouse", "loading"]}, massing=("rect", "L", "Tb"), floors=(1, 1),
   tall=True, size=((11, 15), (10, 13)), min_size=(9, 9), districts=("industrial",), residents=0, features=("skylights",))
_a("factory", "Factory", "factory", "industry", store="machine_shop", rooms={0: ["machine_hall", "loading", "control"]},
   massing=("rect", "L", "Tb"), floors=(1, 1), tall=True, size=((15, 21), (13, 17)), min_size=(13, 11), districts=("industrial",),
   tech=(0.45, 1.0), residents=0, features=("smokestack", "skylights"), labels={"neo": "Kojo", "meridian": "Plant"})
_a("foundry", "Foundry", "factory", "industry", store="smithy", rooms={0: ["machine_hall", "loading"]}, massing=("rect", "Tb"),
   floors=(1, 1), tall=True, size=((13, 17), (11, 15)), min_size=(11, 10), districts=("industrial",), tech=(0.4, 1.0),
   residents=0, features=("smokestack",), labels={"iron": "Steelworks", "stone": "Ore Smelter"})
_a("power_station", "Power Station", "factory", "industry", store="machine_shop", rooms={0: ["machine_hall", "control"]},
   massing=("rect", "L"), floors=(1, 1), tall=True, size=((15, 19), (13, 16)), min_size=(13, 11), districts=("industrial",),
   tech=(0.62, 1.0), residents=0, features=("smokestack",), labels={"meridian": "Power Plant", "elder": "Core Reactor Hall"}, weight=0.5)
_a("data_center", "Data Centre", "office", "industry", store="exchange", stations=["exchange_terminal"],
   rooms={0: ["server", "control"], 1: ["server", "office"]}, massing=("rect", "L"), floors=(2, 2), size=((12, 15), (10, 13)),
   min_size=(11, 9), districts=("industrial", "commercial"), tech=(0.82, 1.0), residents=0, weight=0.5)
_a("research_lab", "Research Institute", "library", "civic", store="apothecary", rooms={0: ["lab", "lab", "lobby"], 1: ["lab", "office", "library"]},
   massing=("L", "T", "U"), floors=(2, 3), size=((13, 16), (11, 14)), min_size=(11, 10), districts=("civic", "industrial"),
   tech=(0.55, 1.0), labels={"elder": "Hall of the Old Science", "meridian": "Research Campus"}, weight=0.6)

# =============================================================================================================== civic
_a("guard_station", "Watch House", "guardhouse", "civic", store="guardhouse",
   rooms={0: ["lobby", "cells", "armory"], 1: ["briefing", "barracks"], 2: ["office", "bunks"]},
   massing=("tower", "L", "T", "rect"), floors=(2, 2), size=((11, 14), (10, 13)), min_size=(9, 9), districts=("civic", "commercial"),
   residents=(1, 3), features=("banners", "lamps"),
   labels={"meridian": "Police Station", "modern": "Police Station", "neo": "Police Station", "elder": "Warden's Hall",
           "aurelian": "Vigiles Station", "frost": "Watch Hall", "sun": "Guard House", "stone": "Garrison Post",
           "ashen": "Enforcers' Post", "iron": "Constabulary", "verdant": "Ranger Station", "hearth": "Watch House"})
_a("koban", "Police Box", "guardhouse", "civic", store="guardhouse", rooms={0: ["lobby"]}, massing=("rect",), floors=(1, 1),
   size=((7, 8), (7, 8)), min_size=(7, 7), districts=("commercial", "residential"), residents=0, features=("lamps",),
   tech=(0.55, 1.0), cultures=("neo", "meridian", "elder"), labels={"neo": "Koban", "meridian": "Police Kiosk", "elder": "Warden Post"})
_a("fire_station", "Fire Watch", "guardhouse", "civic", store="guardhouse",
   rooms={0: ["engine_bay", "lobby"], 1: ["dormitory", "gym"]}, massing=("tower", "L", "rect"), floors=(2, 2),
   size=((12, 15), (10, 13)), min_size=(11, 9), districts=("civic", "commercial"), residents=(1, 2), features=("bell", "lamps"),
   tech=(0.25, 1.0), labels={"meridian": "Fire Station", "modern": "Fire Station", "neo": "Shobo-sho", "aurelian": "Vigiles Fire Post",
                             "elder": "Flame Wardens", "iron": "Fire Brigade"})
_a("prison", "Gaol", "guardhouse", "civic", store="guardhouse", rooms={0: ["lobby", "cells", "cells"], 1: ["cells", "barracks", "office"]},
   massing=("court", "U", "L"), floors=(2, 2), size=((15, 19), (15, 19)), min_size=(13, 13), districts=("civic", "industrial", "outskirts"),
   residents=(1, 2), features=("crenellation",), tech=(0.2, 1.0), labels={"meridian": "Prison", "modern": "Prison", "neo": "Keimusho",
                                                                        "stone": "Dungeon Keep"}, weight=0.5)
_a("barracks", "Barracks", "barracks", "civic", store="guardhouse", rooms={0: ["briefing", "armory", "gym"], 1: ["barracks", "barracks"]},
   massing=("U", "L", "court", "rect"), floors=(2, 2), size=((13, 17), (11, 15)), min_size=(11, 10), districts=("civic", "outskirts"),
   residents=(2, 4), features=("banners", "crenellation"), labels={"aurelian": "Castra", "neo": "Garrison", "stone": "Garrison Hall"})
_a("town_hall", "Town Hall", "townhall", "civic", store="town_hall", rooms={0: ["hall", "office", "archive"], 1: ["chamber", "office"]},
   massing=("tower", "T", "U", "cross"), floors=(2, 2), size=((13, 16), (11, 14)), min_size=(11, 10), districts=("civic",),
   features=("clock", "banners"), labels={"frost": "Thing Hall", "neo": "Town Office", "aurelian": "Curia", "elder": "Remnant Council",
                                          "sun": "Majlis", "stone": "Moot Hall", "ashen": "Boss House", "meridian": "City Hall"})
_a("capitol", "Capitol", "townhall", "civic", store="town_hall", stations=["realtor_desk", "noble_desk"],
   rooms={0: ["atrium", "chamber", "office"], 1: ["chamber", "office", "archive"], "up": ["office", "boardroom"]},
   massing=("cross", "T", "court"), floors=(2, 3), size=((21, 27), (19, 25)), min_size=(17, 17), districts=("civic",),
   features=("portico", "banners", "clock"), labels={"aurelian": "Senate House", "neo": "Prefectural Assembly",
                                                    "elder": "High Seat of the Remnant", "frost": "Althing Hall",
                                                    "stone": "Hall of the Mountain King", "sun": "Grand Divan"},
   weight=0.3, tags=("dome",))
_a("courthouse", "Court House", "townhall", "civic", store="town_hall", rooms={0: ["courtroom", "office"], 1: ["chamber", "archive"]},
   massing=("T", "cross", "rect"), floors=(2, 2), size=((13, 16), (12, 15)), min_size=(11, 11), districts=("civic",),
   features=("portico", "clock"), tech=(0.2, 1.0), labels={"aurelian": "Basilica of Law", "frost": "Law Rock Hall", "neo": "Courthouse"},
   weight=0.6)
_a("clinic", "Clinic", "clinic", "civic", store="clinic", rooms={0: ["ward", "surgery", "waiting"], 1: ["bedroom", "storage"]},
   massing=("L", "T", "rect"), floors=(2, 2), size=((10, 13), (10, 12)), min_size=(9, 9), districts=("civic", "residential"),
   labels={"neo": "Iin", "elder": "House of Healing", "frost": "Healer's Hall"})
_a("hospital", "Hospital", "hospital", "civic", store="clinic", rooms={0: ["lobby", "ward", "surgery"], "up": ["ward", "ward", "surgery"]},
   massing=("T", "U", "L", "setback"), floors=(3, 4), size=((15, 19), (13, 16)), min_size=(13, 11), districts=("civic",),
   tech=(0.45, 1.0), features=("banners",), labels={"elder": "Great House of Healing", "neo": "Byoin"}, weight=0.6)
_a("school", "School", "school", "civic", store="school", rooms={0: ["classroom", "classroom", "lobby"], 1: ["classroom", "library"]},
   massing=("L", "U", "T"), floors=(2, 2), size=((12, 15), (10, 13)), min_size=(10, 9), districts=("residential", "civic"),
   features=("bell",), labels={"neo": "Gakko", "elder": "House of Learning", "frost": "Rune School"})
_a("academy", "Academy", "library", "civic", store="library", stations=["library_desk", "school_desk"],
   rooms={0: ["lecture", "library", "lobby"], 1: ["lecture", "lab", "office"], "up": ["library", "office"]},
   massing=("court", "U", "cross"), floors=(2, 3), size=((17, 21), (15, 19)), min_size=(15, 15), districts=("civic",),
   features=("clock", "banners"), labels={"meridian": "University", "neo": "Daigaku", "elder": "Archive of the Ages",
                                          "aurelian": "Lyceum", "sun": "House of Wisdom"}, weight=0.5)
_a("library", "Library", "library", "civic", store="library", rooms={0: ["library", "library"], 1: ["library", "office"]},
   massing=("T", "cross", "round", "octagon"), floors=(1, 2), size=((11, 14), (11, 13)), min_size=(9, 9), districts=("civic",),
   labels={"elder": "Hall of Records", "neo": "Toshokan"})
_a("museum", "Museum", "museum", "civic", store="museum", rooms={0: ["gallery", "gallery"], 1: ["gallery", "archive"]},
   massing=("T", "cross", "U"), floors=(1, 2), size=((13, 16), (11, 14)), min_size=(11, 10), districts=("civic",), tech=(0.35, 1.0),
   residents=0, features=("banners",), labels={"elder": "Reliquary", "neo": "Hakubutsukan"})
_a("observatory", "Observatory", "library", "civic", store="library", rooms={0: ["library"], 1: ["lab"]}, massing=("round", "octagon"),
   floors=(2, 2), size=((11, 13), (11, 13)), min_size=(11, 11), districts=("civic", "outskirts"), tech=(0.35, 1.0),
   labels={"elder": "Star Vault", "sun": "Star Tower"}, weight=0.4, tags=("dome",))
_a("guildhall", "Guild Hall", "guildhall", "civic", store="builders_guild", rooms={0: ["guild", "hall"], 1: ["office", "chamber"]},
   massing=("T", "L", "tower"), floors=(2, 2), size=((12, 15), (10, 13)), min_size=(10, 9), districts=("commercial", "craft"),
   features=("banners", "clock"), labels={"iron": "Merchants' Exchange Hall", "neo": "Kumiai Hall"}, weight=0.5)
_a("training_hall", "Training Hall", "guildhall", "civic", rooms={0: ["gym", "storage"]}, massing=("rect", "Tb", "L"), floors=(1, 1),
   tall=True, size=((11, 14), (10, 13)), min_size=(9, 9), districts=("civic", "residential"), residents=0,
   labels={"neo": "Dojo", "meridian": "Gym", "aurelian": "Palaestra", "frost": "Fighting Hall", "stone": "Proving Hall"})
_a("embassy", "Embassy", "townhall", "civic", store="manor_office", stations=["noble_desk"],
   rooms={0: ["lobby", "chamber", "office"], 1: ["suite", "office", "bath"]}, massing=("T", "U", "L"), floors=(2, 2),
   size=((13, 16), (11, 14)), min_size=(11, 10), districts=("civic", "noble", "rich"), features=("banners", "portico"),
   labels={"neo": "Consulate", "frost": "Envoys' Hall"}, weight=0.4)

# =============================================================================================================== temples
_a("temple", "Temple", "temple", "temple", store="temple", rooms={0: ["nave"]}, massing=("cross", "T", "Tb", "octagon", "round"),
   floors=(1, 1), tall=True, size=((11, 14), (13, 17)), min_size=(9, 11), districts=("civic",), residents=0,
   labels={"neo": "Shrine Hall", "elder": "Sanctum", "frost": "Stave Temple", "sun": "Sun Temple", "verdant": "Grove Temple",
           "stone": "Hall of the Deep Gods", "ashen": "Rust Chapel", "meridian": "Meeting House"})
_a("chapel", "Chapel", "temple", "temple", store="temple", rooms={0: ["chapel"]}, massing=("rect", "Tb", "octagon"), floors=(1, 1),
   tall=True, size=((7, 9), (9, 12)), min_size=(7, 9), districts=("residential", "civic", "farm"), residents=0,
   labels={"neo": "Hokora", "frost": "Stave Chapel", "elder": "Small Sanctum", "sun": "Prayer House"})
_a("great_temple", "Great Temple", "temple", "temple", store="temple", rooms={0: ["nave", "chapel"]}, massing=("cross", "T", "round"),
   floors=(1, 1), tall="all", size=((17, 21), (21, 27)), min_size=(15, 19), districts=("civic",), residents=0,
   features=("buttresses", "banners"), labels={"hearth": "Cathedral", "iron": "Cathedral", "frost": "Great Stave Church",
                                              "aurelian": "Basilica", "neo": "Grand Shrine", "elder": "Cathedral of the First Light",
                                              "sun": "Great Sun Temple", "stone": "Cathedral of the Deep"}, weight=0.4)
_a("monastery", "Monastery", "temple", "temple", store="temple", rooms={0: ["nave", "library", "dining"], 1: ["dormitory", "dormitory"]},
   massing=("court", "U"), floors=(2, 2), size=((17, 19), (17, 19)), min_size=(15, 15), districts=("civic", "outskirts"),
   residents=(3, 6), features=("bell",), labels={"neo": "Tera", "elder": "Cloister of the Remnant", "sun": "Desert Cloister"}, weight=0.4)
_a("pagoda_temple", "Pagoda", "temple", "temple", store="temple", rooms={0: ["nave"], 1: ["chapel"], "up": ["chapel"]},
   massing=("setback",), massing_opts={"steps": 2}, floors=(3, 4), size=((11, 13), (11, 13)), min_size=(11, 11),
   districts=("civic",), residents=0, cultures=("neo", "elder", "verdant"), labels={"neo": "Five-Storey Pagoda",
                                                                                    "elder": "Jade Pagoda", "verdant": "Tiered Shrine"})
_a("ziggurat_temple", "Step Temple", "temple", "temple", store="temple", rooms={0: ["nave"], 1: ["chapel"], "up": ["chapel"]},
   massing=("setback",), massing_opts={"steps": 2}, floors=(3, 3), size=((13, 15), (13, 15)), min_size=(13, 13),
   districts=("civic",), residents=0, cultures=("sun", "stone", "verdant", "elder", "aurelian"),
   labels={"sun": "Sun Ziggurat", "stone": "Stepped Hall", "verdant": "Jungle Pyramid"}, weight=0.6)

# =============================================================================================================== towers
_a("office_block", "Office Block", "office", "tower", store="exchange", stations=["exchange_terminal"],
   rooms={0: ["lobby", "showroom"], "up": ["office", "office", "boardroom"]}, massing=("podium", "setback", "L"), floors=(4, 7),
   size=((15, 19), (13, 16)), min_size=(13, 12), districts=("commercial", "civic"), tech=(0.6, 1.0), residents=0,
   labels={"neo": "Office Building", "meridian": "Office Tower"}, max_floors=10)
_a("skyscraper", "Skyscraper", "office", "tower", store="exchange", stations=["exchange_terminal"],
   rooms={0: ["lobby", "showroom"], "up": ["office", "office", "boardroom"]}, massing=("setback", "podium"), massing_opts={"steps": 3},
   floors=(10, 16), size=((17, 23), (15, 19)), min_size=(15, 15), districts=("commercial",), tech=(0.72, 1.0), residents=0,
   labels={"meridian": "Skyscraper", "neo": "Neon Tower", "elder": "White Spire", "iron": "Steel Tower"}, max_floors=18, weight=0.5)
_a("arcology", "Arcology", "office", "tower", store="exchange", stations=["exchange_terminal"],
   rooms={0: ["atrium", "showroom", "restaurant"], "up": ["office", "lounge", "greenhouse"]}, massing=("setback",),
   massing_opts={"steps": 4}, floors=(8, 12), size=((21, 25), (19, 23)), min_size=(19, 19), districts=("commercial", "civic"),
   tech=(0.86, 1.0), residents=0, cultures=("meridian", "elder", "neo", "aurelian", "sun"),
   labels={"meridian": "Arcology", "elder": "Living Ziggurat of the Remnant", "neo": "Stacked City", "sun": "Hanging Gardens"},
   max_floors=14, weight=0.3)
_a("mall", "Shopping Arcade", "shop", "tower", store="boutique", rooms={0: ["atrium", "showroom", "showroom"], "up": ["showroom", "restaurant", "lounge"]},
   massing=("podium", "U", "L"), floors=(2, 3), size=((17, 21), (15, 19)), min_size=(15, 13), districts=("commercial",),
   tech=(0.65, 1.0), residents=0, features=("skylights", "banners"), labels={"meridian": "Mall", "neo": "Shotengai Arcade"}, weight=0.5)
_a("media_tower", "Broadcast Tower", "office", "tower", store="print_shop", stations=["printing_press"],
   rooms={0: ["lobby", "studio"], "up": ["studio", "office", "server"]}, massing=("podium", "setback"), floors=(5, 8),
   size=((13, 16), (13, 16)), min_size=(13, 12), districts=("commercial",), tech=(0.7, 1.0), residents=0,
   labels={"meridian": "Media Center", "neo": "Broadcast Center"}, max_floors=10, weight=0.4)

# =============================================================================================================== flats
_a("apartment_block", "Apartment Block", "apartment", "home", rooms={0: ["lobby", "showroom", "storage"], "up": ["unit"]},
   massing=("rect", "L", "T"), floors=(3, 5), size=((15, 19), (12, 15)), min_size=(13, 12), districts=("residential", "poor", "commercial"),
   tech=(0.45, 1.0), residents=0, units=True, labels={"neo": "Mansion Block", "iron": "Workers' Flats", "meridian": "Apartments",
                                                     "aurelian": "Insula", "sun": "Courtyard Flats", "elder": "Dwelling Hall"},
   tags=("fixed_massing",))
_a("apartment_tower", "Apartment Tower", "apartment", "tower", rooms={0: ["lobby", "showroom", "storage"], "up": ["unit"]},
   massing=("podium", "rect", "setback"), floors=(6, 10), size=((15, 19), (13, 16)), min_size=(13, 12), districts=("residential", "commercial"),
   tech=(0.62, 1.0), residents=0, units=True, max_floors=12, labels={"neo": "Tower Mansion", "meridian": "Residential Tower",
                                                                    "elder": "Spire of Dwellings"}, weight=0.6)
_a("terrace_flats", "Terraced Flats", "apartment", "home", rooms={0: ["lobby", "storage"], "up": ["unit"]},
   massing=("setback",), massing_opts={"steps": 2}, floors=(4, 6), size=((17, 21), (15, 19)), min_size=(15, 15),
   districts=("residential", "rich"), tech=(0.7, 1.0), residents=0, units=True, tags=("fixed_massing",),
   labels={"meridian": "Terraced Residences", "elder": "Stepped Dwellings", "sun": "Stepped Flats"}, weight=0.5)

# =============================================================================================================== culture signatures
_a("sun_bazaar", "Covered Bazaar", "shop", "shop", store="general_store", stations=["general_counter", "grocer_stall"],
   rooms={0: ["market", "market", "storage"]}, massing=("court", "cross", "U"), floors=(1, 1), size=((15, 19), (15, 19)),
   min_size=(15, 15), districts=("commercial",), cultures=("sun", "aurelian", "elder"), labels={"sun": "Covered Souk", "aurelian": "Macellum"})
_a("sun_tower_house", "Wind-Tower House", "house", "home", rooms={0: ["living", "kitchen", "storage"], 1: ["bedroom", "bedroom", "bath"]},
   massing=("tower", "L"), floors=(2, 2), size=((11, 13), (10, 12)), min_size=(11, 9), districts=("residential", "rich"),
   cultures=("sun",), labels={"sun": "Wind-Catcher House"})
_a("frost_stave_hall", "Stave Hall", "guildhall", "civic", store="builders_guild", rooms={0: ["hall", "storage"]}, massing=("Tb", "cross", "rect"),
   floors=(1, 1), tall=True, size=((11, 14), (13, 17)), min_size=(11, 13), districts=("civic",), cultures=("frost", "hearth"),
   features=("banners",), labels={"frost": "Great Stave Hall"})
_a("verdant_canopy_hall", "Canopy Hall", "guildhall", "civic", store="builders_guild", rooms={0: ["hall", "greenhouse"]},
   massing=("round", "octagon"), floors=(1, 1), tall=True, size=((13, 15), (13, 15)), min_size=(13, 13), districts=("civic",),
   cultures=("verdant", "elder"), labels={"verdant": "Canopy Hall", "elder": "Living Hall"})
_a("neo_machiya_shop", "Machiya Shop", "shop", "shop", store="general_store", rooms={0: ["showroom", "storage"], 1: ["bedroom", "living"], 2: ["bedroom"]},
   massing=("rect", "Tb"), floors=(2, 3), size=((7, 9), (11, 14)), min_size=(7, 10), districts=("commercial", "residential"),
   cultures=("neo",), features=("kawara_canopy", "noren"), labels={"neo": "Machiya Shop"})
_a("neo_shrine_gate_hall", "Shrine Office", "temple", "temple", store="temple", rooms={0: ["chapel", "office"]}, massing=("L", "rect", "T"),
   floors=(1, 1), size=((10, 12), (9, 11)), min_size=(9, 9), districts=("civic", "residential"), cultures=("neo",),
   labels={"neo": "Shamusho"})
_a("neo_love_hotel", "Neon Hotel", "tavern", "shop", store="tavern", rooms={0: ["lobby", "taproom"], "up": ["guest", "guest"]},
   massing=("rect", "Tb"), floors=(3, 4), size=((9, 11), (10, 12)), min_size=(9, 10), districts=("commercial",), tech=(0.7, 1.0),
   inn_beds=4, cultures=("neo",), labels={"neo": "Neon Inn"})
_a("elder_spire_hall", "Spire Hall", "townhall", "civic", store="town_hall", rooms={0: ["hall", "office"], 1: ["chamber", "archive"]},
   massing=("tower", "cross", "octagon"), floors=(2, 2), size=((13, 15), (11, 14)), min_size=(11, 10), districts=("civic",),
   cultures=("elder",), features=("glyph_band",), labels={"elder": "Spire of Counsel"})
_a("elder_crystal_garden", "Crystal Garden", "shop", "shop", store="florist", rooms={0: ["greenhouse", "showroom"]}, massing=("octagon", "round"),
   floors=(1, 1), tall=True, size=((11, 13), (11, 13)), min_size=(11, 11), districts=("rich", "civic"), cultures=("elder",),
   tags=("glasshouse",), labels={"elder": "Crystal Garden"})
_a("stone_deep_hall", "Deep Hall", "guildhall", "civic", store="masonry", stations=["stonecutter"], rooms={0: ["hall", "workshop"]},
   massing=("rect", "octagon"), floors=(1, 1), tall=True, size=((11, 14), (11, 14)), min_size=(11, 11), districts=("civic", "craft"),
   cultures=("stone",), features=("crenellation", "buttresses"), labels={"stone": "Deep Hall"})
_a("stone_keep", "Keep", "barracks", "civic", store="guardhouse", rooms={0: ["briefing", "armory"], 1: ["barracks", "office"], 2: ["barracks"]},
   massing=("rect", "tower"), floors=(3, 3), size=((11, 13), (11, 13)), min_size=(11, 11), districts=("civic",),
   cultures=("stone", "hearth", "frost", "aurelian", "iron"), features=("crenellation", "banners"), labels={"stone": "Mountain Keep"})
_a("ashen_scrap_fort", "Scrap Fort", "barracks", "civic", store="guardhouse", rooms={0: ["briefing", "armory"], 1: ["barracks"]},
   massing=("L", "rect", "U"), floors=(2, 2), size=((11, 14), (11, 13)), min_size=(10, 10), districts=("civic", "poor"),
   cultures=("ashen",), features=("crenellation",), labels={"ashen": "Scrap Fort"})
_a("ashen_salvage_yard", "Salvage Yard", "workshop", "craft", store="machine_shop", rooms={0: ["machine_hall", "storage"]},
   massing=("L", "rect"), floors=(1, 1), tall=True, size=((11, 14), (10, 13)), min_size=(9, 9), districts=("industrial", "poor"),
   cultures=("ashen", "iron"), labels={"ashen": "Salvage Yard"})
_a("ashen_water_still", "Water Still", "workshop", "craft", store="brewery", rooms={0: ["workshop", "storage"]}, massing=("round", "octagon", "rect"),
   floors=(1, 1), size=((9, 11), (9, 11)), min_size=(9, 9), districts=("poor", "industrial"), cultures=("ashen",),
   labels={"ashen": "Water Still"})
_a("ashen_fight_pit", "Fight Pit", "guildhall", "civic", rooms={0: ["gym", "lounge"]}, massing=("octagon", "round", "rect"), floors=(1, 1),
   tall=True, size=((13, 15), (13, 15)), min_size=(13, 13), districts=("poor", "commercial"), cultures=("ashen",), residents=0,
   labels={"ashen": "Fight Pit"})
_a("ashen_radio_shack", "Radio Shack", "workshop", "craft", store="machine_shop", rooms={0: ["workshop", "control"]},
   massing=("rect", "L"), floors=(1, 2), size=((8, 10), (8, 10)), min_size=(7, 7), districts=("poor", "commercial"),
   cultures=("ashen", "iron"), tech=(0.4, 1.0), labels={"ashen": "Radio Shack"})
_a("ashen_bunker", "Bunker", "house", "home", rooms={0: ["living", "storage", "bedroom"]}, massing=("rect", "L"), floors=(1, 1),
   size=((9, 11), (9, 11)), min_size=(8, 8), districts=("poor", "residential"), cultures=("ashen",), residents=(2, 4),
   features=("crenellation",), labels={"ashen": "Bunker Home"})
_a("ashen_market", "Scrap Market", "shop", "shop", store="pawnshop", rooms={0: ["market", "storage"]}, massing=("L", "U", "rect"), floors=(1, 1),
   size=((11, 14), (10, 13)), min_size=(10, 9), districts=("commercial", "poor"), cultures=("ashen",), labels={"ashen": "Scrap Market"})
_a("ashen_chop_shop", "Chop Shop", "workshop", "craft", store="gunsmith", rooms={0: ["workshop", "storage"]}, massing=("rect", "L"),
   floors=(1, 1), size=((8, 11), (8, 10)), min_size=(7, 7), districts=("poor", "industrial"), cultures=("ashen",), tech=(0.0, 1.0),
   labels={"ashen": "Chop Shop"})
_a("ashen_shelter", "Shelter Hall", "house", "home", rooms={0: ["dormitory", "kitchen", "storage"]}, massing=("rect", "L", "Tb"), floors=(1, 1),
   tall=True, size=((11, 13), (9, 12)), min_size=(9, 9), districts=("poor", "slum"), cultures=("ashen",), residents=(4, 6),
   labels={"ashen": "Shelter Hall"})
_a("iron_rail_depot", "Rail Depot", "warehouse", "industry", rooms={0: ["warehouse", "loading", "waiting"]}, massing=("rect", "Tb", "L"),
   floors=(1, 1), tall=True, size=((15, 19), (11, 14)), min_size=(13, 10), districts=("industrial",), tech=(0.5, 1.0),
   cultures=("iron", "meridian", "ashen"), residents=0, labels={"iron": "Rail Depot"})
_a("iron_gasworks", "Gasworks", "factory", "industry", store="chandlery", rooms={0: ["machine_hall", "control"]}, massing=("rect", "round", "L"),
   floors=(1, 1), tall=True, size=((13, 15), (11, 14)), min_size=(11, 11), districts=("industrial",), tech=(0.5, 0.9),
   cultures=("iron", "meridian", "hearth"), residents=0, features=("smokestack",), labels={"iron": "Gasworks"})
_a("aurelian_forum_hall", "Basilica Hall", "townhall", "civic", store="town_hall", rooms={0: ["hall", "courtroom", "office"]},
   massing=("rect", "T", "cross"), floors=(1, 1), tall=True, size=((15, 19), (11, 14)), min_size=(13, 10), districts=("civic",),
   cultures=("aurelian", "sun"), features=("colonnade",), labels={"aurelian": "Forum Basilica"})
_a("hearth_mill_house", "Mill House", "workshop", "craft", store="seed_store", rooms={0: ["workshop", "storage"], 1: ["bedroom"]},
   massing=("L", "Tb"), floors=(2, 2), size=((10, 12), (9, 11)), min_size=(9, 9), districts=("farm", "craft"),
   cultures=("hearth", "frost", "aurelian", "iron"), features=("chimney",), labels={"hearth": "Mill House"})


# =============================================================================================================== megastructures
# raised by builders of their own (megas3.py): the planner sets them in whole blocks - or in blocks merged across a
# street (city3.TownPlanner3._superblocks) - of the great towns
_a("stadium", "Stadium", "stadium", "mega", builder="stadium", size=((35, 65), (31, 61)), min_size=(35, 31),
   districts=("civic",), tech=(0.2, 1.0), residents=0, tags=("mega",),
   labels={"aurelian": "Colosseum", "sun": "Grand Arena", "ashen": "Fight Dome", "neo": "Dome Stadium", "frost": "Games Bowl",
           "elder": "Hall of Contests", "old": "Arena"})
_a("castle", "Castle", "palace", "mega", builder="castle", stations=["guard_post"], size=((29, 49), (29, 47)), min_size=(29, 29),
   districts=("civic", "noble"), tech=(0.0, 0.7), residents=(3, 5), tags=("mega", "fortified"),
   cultures=("hearth", "frost", "stone", "iron", "aurelian", "neo", "verdant", "sun", "elder"),
   labels={"stone": "Hold", "frost": "Jarl's Fortress", "sun": "Kasbah", "neo": "Castle Keep", "elder": "Citadel",
           "aurelian": "Castra", "verdant": "Thorn Keep"})
_a("biodome", "Biodome", "biodome", "mega", builder="biodome", size=((25, 49), (29, 53)), min_size=(23, 27),
   districts=("civic",), tech=(0.62, 1.0), residents=0, tags=("mega", "glasshouse"),
   labels={"elder": "Crystal Conservatory", "verdant": "Living Dome", "neo": "Sky Garden", "sun": "Palm House"})
_a("grand_arch", "Triumphal Arch", "monument", "mega", builder="grand_arch", size=((19, 33), (11, 17)), min_size=(17, 11),
   districts=("civic",), residents=0, tags=("mega",), labels={"modern": "Gateway Arches", "old": "Arch of Heroes"})
_a("sky_needle", "Sky Needle", "tower", "mega", builder="sky_needle", size=((15, 21), (15, 21)), min_size=(15, 15),
   districts=("civic", "financial"), tech=(0.78, 1.0), residents=0, tags=("mega",), exclude=("ashen",),
   labels={"neo": "Sky Tree", "elder": "Star Spire", "sun": "Sun Spire"})


# =============================================================================================================== androids
# (sentient/androids: only towns whose world has androids ever plan one - city3._megas and CIVIC)
_a("android_factory", "Android Factory", "workshop", "industry", store="android_factory",
   rooms={0: ["android_showroom", "android_works"], 1: ["office", "lab"]}, massing=("rect", "L"), floors=(1, 2),
   size=((15, 19), (14, 18)), min_size=(12, 12), districts=("industrial", "commercial"), tech=(0.45, 1.0), residents=0,
   features=("skylights", "sign"), labels={"neo": "Android Kojo", "meridian": "Android Works", "iron": "Automaton Works", "elder": "House of Made Hands",
                                          "aurelian": "Automata Hall", "ashen": "Body Shop"})
_a("android_recycler", "Android Recycling Center", "workshop", "industry", store="android_recycler",
   rooms={0: ["android_intake", "android_yard"]}, massing=("rect", "L"), floors=(1, 1), tall=True, size=((15, 19), (14, 18)), min_size=(12, 12),
   districts=("industrial", "poor", "slum"), tech=(0.4, 1.0), residents=0, features=("smokestack", "sign"),
   labels={"neo": "Android Reclamation Hall", "meridian": "Android Recycling Center", "iron": "Reclamation Works", "ashen": "Head Market"})
_a("android_body_shop", "Android Body Shop", "workshop", "shop", store="android_factory", rooms={0: ["android_shop"], 1: ["bedroom", "living"]},
   massing=("rect", "L"), floors=(1, 2), size=((9, 12), (9, 12)), min_size=(8, 8), districts=("commercial", "industrial"), tech=(0.45, 1.0),
   features=("sign",), labels={"neo": "Android Clinic", "iron": "Automaton Fitter's", "elder": "Mender of Made Hands"}, weight=0.6)
_a("android_breaker", "Breaker's Yard", "workshop", "industry", store="android_recycler", rooms={0: ["android_yard"]}, massing=("rect", "L"),
   floors=(1, 1), size=((9, 13), (9, 12)), min_size=(8, 8), districts=("industrial", "poor", "slum"), tech=(0.3, 1.0), residents=0,
   features=("sign",), labels={"ashen": "Head Market", "neo": "Android Scrapyard"}, weight=0.6)

_a("android_house", "Processing House", "warehouse", "industry", rooms={0: ["house_intake", "house_hall", "house_vats"], 1: ["house_chapel", "house_records"]},
   massing=("rect", "L"), floors=(2, 2), size=((17, 21), (16, 20)), min_size=(14, 14), districts=("industrial", "poor", "slum"), tech=(0.55, 1.0), residents=0,
   features=("smokestack",), labels={"neo": "Bureau of Reuse", "meridian": "Processing House", "iron": "The Quiet Works", "ashen": "The Warm House", "elder": "House of Borrowed Voices",
                                     "aurelian": "Hospice of the Useful", "stone": "The Lower House"}, weight=0.0)

# =============================================================================================================== variety
# every ordinary building may also take the cross-gabled or corner-cut shapes; halls the aisled one (the culture's design
# language decides which it favours, and how often)
for _x in _LIST:
    if _x.role in ("home", "shop", "craft", "civic") and not _x.tall and _x.id not in ("koban", "tower_house") \
            and "fixed_massing" not in _x.tags:
        extra = tuple(k for k in ("xgable", "chamfer") if k not in _x.massing)
        _x.massing = _x.massing[:2] + extra + _x.massing[2:]
    if (_x.tall or _x.role == "temple") and _x.size[0][1] >= 13 and "aisled" not in _x.massing and "fixed_massing" not in _x.tags:
        _x.massing = _x.massing + ("aisled",)
for _id in ("guard_station", "barracks", "prison", "stone_keep", "ashen_scrap_fort"):
    pass
_FORT = ("barracks", "prison", "stone_keep", "ashen_scrap_fort")

# the smallest lot a store or service can stand on is the generation-2 minimum for its kind (the engine builds simpler
# shapes on small lots): a town of narrow lots still gets every store and service it needs
_MIN_BY_KIND = {"shop": (7, 7), "workshop": (7, 7), "tavern": (9, 8), "temple": (8, 8), "townhall": (8, 8), "library": (7, 7),
                "school": (7, 7), "clinic": (7, 7), "bank": (7, 7), "exchange": (8, 7), "guardhouse": (7, 7), "guildhall": (8, 7),
                "music_hall": (9, 9), "barn": (9, 8), "stables": (9, 7), "cafe": (8, 7), "noodle": (7, 7), "arcade": (8, 8),
                "konbini": (7, 7), "museum": (9, 9), "lodge": (8, 8)}
for _x in _LIST:
    if _x.role in ("tower",) or _x.id in ("capitol", "academy", "great_temple", "monastery", "noble_palace", "prison", "sun_bazaar",
                                          "courtyard_house", "rail_station", "hotel", "department_store", "bathhouse", "pagoda_temple",
                                          "ziggurat_temple", "terrace_villa", "observatory", "embassy", "banquet_hall", "android_factory",
                                          "android_recycler", "android_body_shop", "android_breaker", "android_house"):
        continue
    m = _MIN_BY_KIND.get(_x.kind)
    if m and (_x.min_size[0] > m[0] or _x.min_size[1] > m[1]) and _x.store:
        _x.min_size = (min(_x.min_size[0], m[0]), min(_x.min_size[1], m[1]))

# =============================================================================================================== lookups
ARCHETYPES = {a.id: a for a in _LIST}
for _id in _FORT:
    ARCHETYPES[_id].tags.add("fortified")
ARCHETYPES["guard_station"].tags.add("fortified")
for _id in ("pagoda_temple",):
    ARCHETYPES[_id].tags.update({"pagoda", "fixed_massing"})
for _id in ("ziggurat_temple", "terrace_villa", "arcology"):
    ARCHETYPES[_id].tags.add("fixed_massing")
ARCHETYPES["skyscraper"].features = ARCHETYPES["skyscraper"].features + ("crown",)

_DEFAULTS = {"house": "family_house", "shack": "shack", "farmhouse": "farmhouse", "manor": "manor", "shop": "general_store",
             "workshop": "smithy", "tavern": "tavern", "temple": "temple", "townhall": "town_hall", "library": "library",
             "school": "school", "clinic": "clinic", "bank": "bank", "exchange": "exchange", "guardhouse": "guard_station",
             "guildhall": "builders_guild", "music_hall": "theatre", "barn": "barn", "warehouse": "warehouse", "cafe": "cafe",
             "noodle": "noodle_bar", "arcade": "arcade", "konbini": "convenience_store", "museum": "museum", "lodge": "explorers_lodge",
             "stables": "stables", "factory": "factory", "palace": "noble_palace", "hospital": "hospital", "barracks": "barracks",
             "office": "office_block", "stadium": "stadium", "biodome": "biodome", "monument": "grand_arch",
             "tower": "sky_needle"}
# a store's own archetype (the planner and the builders pick the store's archetype by its store id)
STORE_ARCH = {}
for _a_ in _LIST:
    if _a_.store and _a_.store not in STORE_ARCH and _a_.cultures is None:
        STORE_ARCH[_a_.store] = _a_.id
STORE_ARCH.update({"general_store": "general_store", "tavern": "tavern", "guardhouse": "guard_station", "town_hall": "town_hall",
                   "library": "library", "temple": "temple", "clinic": "clinic", "bank": "bank", "exchange": "exchange",
                   "music_hall": "theatre", "builders_guild": "builders_guild", "manor_office": "manor", "eatery": "restaurant",
                   "coffee_shop": "cafe", "boutique": "boutique", "seed_store": "seed_store", "machine_shop": "machine_shop",
                   "barbershop": "barbershop", "convenience_store": "convenience_store", "apothecary": "apothecary",
                   "florist": "florist", "smithy": "smithy", "pawnshop": "pawnshop", "brewery": "brewery",
                   "print_shop": "print_shop", "masonry": "masonry", "gunsmith": "gunsmith", "chandlery": "chandlery"})


# =============================================================================================================== the great works
# generation 4's megastructures (arch4/great.py): never in the list the older generations draw from
_GREAT = []


def _g(aid, label, kind, builder, size, cultures, **kw):
    a = A(aid, label, kind, "mega", builder=builder, size=((size[0], size[0]), (size[1], size[1])), min_size=kw.pop("least", size), cultures=cultures,
          residents=0, tags=("mega", "great"), **kw)
    ARCHETYPES[aid] = a
    _GREAT.append(a)
    return a


_g("great_tower", "Tower", "office", "great_tower", (31, 31), ("meridian", "neo", "iron"), store="exchange", stations=["exchange_terminal"], districts=("financial", "commercial"), tech=(0.45, 1.0),
   least=(23, 23), labels={"iron": "Exchange Tower", "neo": "Megatower", "meridian": "Skyscraper"})
_g("great_twins", "Twin Towers", "office", "great_twins", (47, 27), ("neo", "meridian"), store="exchange", stations=["exchange_terminal"], districts=("financial",), tech=(0.8, 1.0), least=(43, 25),
   labels={"neo": "Sky Bridge Arcology", "meridian": "Twin Towers"})
_g("great_spire", "Turning Spire", "library", "great_spire", (25, 25), ("elder", "neo", "frost"), store="library", stations=[], districts=("civic",), least=(23, 23),
   labels={"elder": "Star Spire", "frost": "Watchers' Spire", "neo": "Helix"})
_g("great_basilica", "Basilica", "temple", "great_basilica", (41, 57), ("aurelian", "sun", "elder", "iron"), store="temple", stations=[], districts=("civic",), least=(41, 51),
   labels={"sun": "Temple of the Sun", "iron": "Cathedral of Labour", "elder": "Hall of Voices"})
_g("great_cathedral", "Cathedral", "temple", "great_cathedral", (37, 65), ("frost", "hearth", "iron", "stone"), store="temple", stations=[], districts=("civic",), least=(35, 55),
   labels={"stone": "Delvers' Cathedral", "frost": "Spire Cathedral"})
_g("great_station", "Grand Terminus", "market_hall", "great_station", (45, 63), ("iron", "meridian", "aurelian"), districts=("commercial",), tech=(0.4, 1.0), least=(41, 51),
   labels={"meridian": "Central Station", "aurelian": "Grand Galleria"})
_g("great_ziggurat", "Ziggurat", "temple", "great_ziggurat", (51, 62), ("sun", "elder", "ashen"), store="temple", stations=[], districts=("civic",), least=(45, 56), labels={"ashen": "The Heap", "elder": "Terraced Archive"})
_g("great_tree", "World Tree", "tavern", "great_tree", (45, 45), ("verdant", "elder", "hearth"), store="tavern", districts=("civic",), least=(39, 39), labels={"hearth": "Elder Oak"})
_g("great_gate", "Mountain Gate", "palace", "great_gate", (57, 45), ("stone", "frost"), districts=("civic",), least=(51, 39), labels={"stone": "Gate of the Deep", "frost": "Hall of the Giants"})
_g("great_wreck", "Landship", "tavern", "great_wreck", (61, 33), ("ashen",), store="tavern", districts=("civic", "industrial"), least=(55, 29), labels={"ashen": "The Landship"})
_g("great_colossus", "Colossus", "museum", "great_colossus", (25, 25), ("aurelian", "sun", "stone", "hearth", "frost", "iron", "neo", "meridian", "verdant", "ashen", "elder"), districts=("civic",),
   least=(23, 23), labels={"neo": "Titan", "meridian": "Monument", "ashen": "Scrap God"})
_g("great_works", "The Works", "factory", "great_works", (61, 49), ("meridian", "neo", "iron", "ashen"), store="android_factory", districts=("industrial",), tech=(0.45, 1.0), least=(53, 43),
   labels={"neo": "Android Foundry", "ashen": "The Body Mill", "iron": "Automaton Mills"})
# where they end (arch4/reclaim.py; what goes on in it: androids/plant/).  Everywhere that has androids, whoever lives there
_g("great_reclaim", "Reclamation Works", "factory", "great_reclaim", (57, 51), None, store="android_recycler", stations=["recycler_press"], districts=("industrial",), tech=(0.3, 1.0), least=(57, 51),
   labels={"neo": "Android Reclamation Hall", "meridian": "Android Recycling Center", "iron": "Reclamation Works", "ashen": "The Pit", "elder": "House of Unmaking", "aurelian": "Foundry of the Used"})


# ... and the one a metropolis has: the Descent (arch4/reclaim2.py, androids/plant/grand.py)
_g("grand_reclaim", "Central Reclamation", "factory", "grand_reclaim", (101, 89), None, store="android_recycler", stations=["recycler_press"], districts=("industrial",), tech=(0.3, 1.0), least=(101, 89),
   labels={"neo": "The Reclamation Spire", "meridian": "Central Reclamation Exchange", "iron": "Grand Reclamation Mill", "ashen": "The Maw", "elder": "The House of a Thousand Endings", "aurelian": "Imperial Foundry of the Used"})


def catalogue_for(culture, tech=None, era=None, gen=3):
    out = [a for a in _LIST if a.allowed(culture, era=era)]
    if gen >= 4:
        out += [a for a in _GREAT if a.allowed(culture, era=era)]
    if tech is not None:
        out = [a for a in out if a.in_tech(tech)]
    return out


def default_for(kind, store=None):
    if store and store in STORE_ARCH:
        return ARCHETYPES[STORE_ARCH[store]]
    return ARCHETYPES.get(_DEFAULTS.get(kind, "family_house"))


def get(arch_id):
    return ARCHETYPES.get(arch_id)
