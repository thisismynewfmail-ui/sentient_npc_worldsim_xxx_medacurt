"""World options: what a new world is made of, chosen on the New World screen.

The terrain (and its shaping sliders), the age the world is set in, its settlements and the sites of the lost age.
Every option has a default that reproduces the worlds made before options existed, exactly: a world whose saved data
carries no options (or only defaults) is generated as it always was.  Options are saved with the world - in
world.json (meta "world_options"), in the map features ("opts", the ones the land and the chunks depend on) and in the
history ("opts") - so a reload regenerates it identically.

normalize(d) gives the full, valid set (unknown keys dropped, values clamped); map_opts / hist_opts the parts the world
map and the history need, without the defaults (an empty dict means "made as before").  SCHEMA describes every option
for the New World screen (sentient/app.py serves it at /api/world_options; web/js/menu.js builds the form from it).
One option changes neither land nor history: "llm_lore" (the language model writes the world's lore on top of the
built-in one while the world is made - sentient/world/lore.py, docs/lore.md); it is kept only in world.json.
"""
import math

GEN_OPTIONS_VERSION = 1

# ------------------------------------------------------------------------------------------------ terrain types
TERRAINS = [
    ("continents", "Continents", "Several continents and islands, long mountain chains, rivers draining to the sea (the classic world)."),
    ("pangaea", "Pangaea", "One great supercontinent ringed by ocean: dry deep interiors, inland seas, an old mountain spine."),
    ("archipelago", "Archipelago", "Hundreds of islands scattered over shallow seas - coasts everywhere, every town a harbour."),
    ("highlands", "Highlands", "High plateaus broken by escarpments, deep river valleys between them and the highest peaks."),
    ("canyonlands", "Canyonlands", "Red mesas and buttes, canyons with banded walls, badlands, hoodoos and natural stone arches."),
    ("fjords", "Fjords", "Glacial coasts cut by steep-walled sounds, mountains straight out of the sea, cold forests."),
    ("great_rivers", "Great Rivers", "Broad flat river plains, wide slow rivers with deltas, lakes and wetlands everywhere."),
    ("frozen", "Frozen World", "An ice age: ice sheets and glaciers, tundra and taiga, frozen seas, a thin green belt in the south."),
    ("tropical", "Tropical World", "Warm and wet from pole to pole: jungles, bamboo, savanna, swamps and palm-lined beaches."),
    ("volcanic_isles", "Volcanic Isles", "Islands raised by fire: smoking cones with lava in their craters, black rock and obsidian."),
]
TERRAIN_KEYS = [t[0] for t in TERRAINS]

# ------------------------------------------------------------------------------------------------ eras
ERAS = [
    ("mixed", "Mixed ages", "Every people at its own stage: thatch villages, iron towns, the towers of the Meridian and the "
                            "neon streets of the Prefectures side by side (the classic world)."),
    ("ancient", "Ancient", "Bronze and iron: great temples, palaces and walled villages, roads of beaten earth, torchlight, almost no machines."),
    ("medieval", "Medieval", "Castles, cathedrals, monasteries and market towns; torches and candles, cobbles in the richest streets."),
    ("renaissance", "Age of Sail", "Merchant cities and harbours, lighthouses, printing presses, banks, the first muskets."),
    ("industrial", "Industrial", "Factories, foundries and smoke, brick terraces, gas and electric light, telegraph and engines."),
    ("modern", "Modern (2026)", "Megacities of towers, asphalt and traffic lights, cafés, konbini and arcades, a phone in every pocket."),
    ("future", "Future", "Glass, steel and neon: high-tech cities lit all night, towers everywhere, the whole world connected."),
]
ERA_KEYS = [e[0] for e in ERAS]

# ------------------------------------------------------------------------------------------------ settlements, sites
SETTLEMENT_KINDS = [
    ("hamlet", "Hamlets"), ("village", "Villages"), ("town", "Towns"), ("city", "Cities"), ("metropolis", "Metropolises"),
    ("fortress", "Fortresses"), ("monastery", "Monasteries"), ("mining", "Mining towns"), ("fishing", "Fishing towns"),
    ("farm", "Farm towns"), ("industrial", "Industrial towns"), ("camp", "Camps"),
]
KIND_KEYS = [k[0] for k in SETTLEMENT_KINDS]
LOST_KINDS = [
    ("ancient_vault", "Vaults"), ("overgrown_temple", "Overgrown temples"), ("ziggurat", "Ziggurats"),
    ("mountain_gate", "Mountain gates"), ("stone_circle", "Stone circles"), ("dragon_shrine", "Dragon shrines"),
]
LOST_KEYS = [k[0] for k in LOST_KINDS]
STARTS = [
    ("town", "A town or village"), ("city", "A city"), ("village", "A village"), ("hamlet", "A hamlet"), ("farm", "A farm town"),
    ("fishing", "A fishing town"), ("mining", "A mining town"), ("fortress", "A fortress"), ("monastery", "A monastery"),
    ("capital", "A capital"), ("wilderness", "The wilderness (near a road)"), ("random", "Anywhere"),
]
START_KEYS = [s[0] for s in STARTS]

# ------------------------------------------------------------------------------------------------ sizes
# measured on a 4-core machine (see docs/worldgen.md, "Sizes"): creation time, peak memory, save size right after creation
SIZES = [
    {"size": 2048, "label": "Region", "secs": 10, "mem": 80, "disk": 13, "towns": "50-60"},
    {"size": 4096, "label": "Continent", "secs": 20, "mem": 160, "disk": 38, "towns": "about 150"},
    {"size": 8192, "label": "Vast lands", "secs": 35, "mem": 300, "disk": 83, "towns": "about 370"},
    {"size": 16384, "label": "Huge", "secs": 30, "mem": 260, "disk": 22, "towns": "about 800", "lazy": True},
    {"size": 32768, "label": "Immense", "secs": 40, "mem": 310, "disk": 25, "towns": "about 1700", "lazy": True},
]
SIZE_KEYS = [s["size"] for s in SIZES]
LAZY_SIZE = 16384          # from this size on, towns are surveyed and peopled when someone first comes near (see npcs.py)


def snap_size(v):
    """The nearest offered size (older clients send 2048 / 4096 / 8192)."""
    try:
        v = int(v)
    except (TypeError, ValueError):
        return 4096
    if v < 3000:
        return 2048
    if v < 6000:
        return 4096
    if v < 12000:
        return 8192
    if v < 24000:
        return 16384
    return 32768


# ------------------------------------------------------------------------------------------------ defaults
SLIDERS = ("sea", "mountains", "rugged", "rivers", "climate", "biome_scale", "density")
DEFAULTS = {
    "terrain": "continents", "sea": 0.0, "mountains": 0.0, "rugged": 0.0, "rivers": 0.0, "climate": 0.0, "biome_scale": 0.0,
    "era": "mixed", "density": 0.0, "kinds": list(KIND_KEYS), "lost": 1.0, "lost_kinds": list(LOST_KEYS), "ruins": 1.0,
    "hidden": True, "llm_lore": False, "hollow": "sometimes", "androids": "standard",
}
# the Hollow (sentient/hollow/, docs/hollow.md): how likely a world is to hold alien hives, and how many.  Like "llm_lore" it
# is in neither MAP_KEYS nor HIST_KEYS: the hives are stamped into the chunks at runtime and change no land or history
HOLLOW = [
    ("off", "Never", "No alien hives in this world."),
    ("rare", "Rarely", "Now and then a world holds a single hive (about one world in four)."),
    ("sometimes", "Sometimes", "About half of all worlds hold a hive or two, near a town and just out of its sight."),
    ("often", "Often", "Most worlds hold a few hives."),
    ("always", "Always", "Every world holds hives, near several towns."),
]
HOLLOW_KEYS = [h[0] for h in HOLLOW]
# androids (sentient/androids/, docs/androids.md): manufactured people in the towns that know how to make them, or can afford to buy
# them old.  Decides only which towns carry a level of them ("androids" on the town: genesis.create_world, android_level below);
# neither the land nor the history changes
ANDROIDS = [
    ("off", "None", "Nobody ever built one. (Factories, recyclers and machines never appear.)"),
    ("few", "Few", "A rarity: a handful in the richest cities."),
    ("standard", "Some", "Every modern city makes and mends them, and has a yard where they end; poorer places run on the worn-out ones."),
    ("many", "Many", "There are more of them than anybody admits: at every counter, on every site, in every lamp."),
]
ANDROID_KEYS = [a[0] for a in ANDROIDS]
ANDROID_K = {"off": 0.0, "few": 0.45, "standard": 1.0, "many": 1.8}
# the options the world map (and so the chunk generator) depends on, and those the history depends on.  "llm_lore" (the
# language model writes the world's lore on top of the built-in one, sentient/world/lore.py) is in neither: it changes
# no land and no history, only the stories told about them.
MAP_KEYS = ("terrain", "sea", "mountains", "rugged", "rivers", "climate", "biome_scale", "density", "lost", "lost_kinds", "ruins")
HIST_KEYS = ("era", "density", "kinds", "ruins", "hidden")


def _num(v, lo, hi, default):
    try:
        v = float(v)
    except (TypeError, ValueError):
        return default
    if math.isnan(v):
        return default
    return round(max(lo, min(hi, v)), 3)


def _subset(v, keys, default):
    if v is None:
        return list(default)
    if isinstance(v, str):
        v = [x.strip() for x in v.split(",")]
    try:
        s = [k for k in keys if k in set(v)]
    except TypeError:
        return list(default)
    return s


def _flag(v, default):
    if v is None:
        return default
    return v if isinstance(v, bool) else str(v).strip().lower() not in ("0", "false", "no", "off", "", "none")


def normalize(d):
    """A full, valid set of world options from whatever was sent or saved (missing or unknown -> default)."""
    d = d if isinstance(d, dict) else {}
    o = dict(DEFAULTS)
    t = d.get("terrain")
    o["terrain"] = t if t in TERRAIN_KEYS else DEFAULTS["terrain"]
    e = d.get("era")
    o["era"] = e if e in ERA_KEYS else DEFAULTS["era"]
    for k in SLIDERS:
        o[k] = _num(d.get(k), -1.0, 1.0, DEFAULTS[k])
    o["lost"] = _num(d.get("lost"), 0.0, 2.0, DEFAULTS["lost"])
    o["ruins"] = _num(d.get("ruins"), 0.0, 2.0, DEFAULTS["ruins"])
    o["kinds"] = _subset(d.get("kinds"), KIND_KEYS, DEFAULTS["kinds"])
    if not o["kinds"]:
        o["kinds"] = list(KIND_KEYS)             # (nothing chosen: every kind)
    o["lost_kinds"] = _subset(d.get("lost_kinds"), LOST_KEYS, DEFAULTS["lost_kinds"])
    h = d.get("hidden", DEFAULTS["hidden"])
    o["hidden"] = h if isinstance(h, bool) else str(h).lower() not in ("0", "false", "no", "off", "")
    o["llm_lore"] = _flag(d.get("llm_lore"), DEFAULTS["llm_lore"])
    hv = d.get("hollow")
    o["hollow"] = hv if hv in HOLLOW_KEYS else DEFAULTS["hollow"]
    av = d.get("androids")
    o["androids"] = av if av in ANDROID_KEYS else DEFAULTS["androids"]
    return o


def android_level(t, opts):
    """How many androids a town has for its size (0 none .. 1 a modern city's .. 1.8): by what it knows how to make, or can buy."""
    k = ANDROID_K[normalize(opts)["androids"]]
    tech = float(t.get("tech", 0.4) or 0.0)
    if k <= 0 or tech < 0.45 or t.get("destroyed") or t.get("hidden"):
        return 0.0
    return round(min(1.0, 0.25 + (tech - 0.45) * 2.4) * k, 3)


def _changed(o, keys):
    out = {}
    for k in keys:
        v = o.get(k, DEFAULTS[k])
        dv = DEFAULTS[k]
        if isinstance(dv, list):
            if sorted(v) != sorted(dv):
                out[k] = list(v)
        elif v != dv:
            out[k] = v
    return out


def map_opts(o):
    """The options the world map depends on, without defaults (empty: the map is made exactly as before options)."""
    return _changed(normalize(o), MAP_KEYS)


def hist_opts(o):
    """The options the history depends on, without defaults."""
    return _changed(normalize(o), HIST_KEYS)


def is_default(o):
    return not _changed(normalize(o), tuple(DEFAULTS))


def summary(o):
    """A short description for the Load list: 'Canyonlands, Ancient'."""
    o = normalize(o)
    t = dict((k, lab) for k, lab, _ in TERRAINS)[o["terrain"]]
    e = dict((k, lab) for k, lab, _ in ERAS)[o["era"]]
    return t if o["era"] == "mixed" else "%s, %s" % (t, e)


def label_of(table, key):
    for row in table:
        if row[0] == key:
            return row[1]
    return key


# ------------------------------------------------------------------------------------------------ the New World screen
def schema():
    """Everything the New World screen needs to draw the options: sections, labels, short descriptions, ranges."""
    def slider(key, label, desc, words, lo=-1.0, hi=1.0, step=0.25, advanced=True):
        # words: [at the minimum, below the default, the default, above it, at the maximum]
        return {"key": key, "type": "slider", "label": label, "desc": desc, "min": lo, "max": hi, "step": step,
                "default": DEFAULTS[key], "words": list(words), "advanced": advanced}
    return {
        "version": GEN_OPTIONS_VERSION,
        "sizes": SIZES,
        "sections": [
            {"id": "land", "title": "Land", "options": [
                {"key": "terrain", "type": "choice", "label": "Terrain", "default": DEFAULTS["terrain"],
                 "desc": "The shape of the world: how land and sea, mountains, rivers and ice are laid out.",
                 "choices": [{"value": k, "label": lab, "desc": desc} for k, lab, desc in TERRAINS]},
                slider("sea", "Sea", "How much of the world lies under the sea.",
                       ["Mostly land", "More land", "Normal", "More sea", "Mostly sea"]),
                slider("mountains", "Mountains", "How many mountain ranges, and how high they rise.",
                       ["Low and few", "Lower", "Normal", "Higher", "High and many"]),
                slider("rugged", "Ruggedness", "Rolling hills and cliffs, terraces and broken ground.",
                       ["Gentle", "Gentler", "Normal", "Rougher", "Rugged"]),
                slider("rivers", "Rivers", "How many rivers drain the land, and how broad they grow.",
                       ["Few", "Fewer", "Normal", "More", "Many"]),
                slider("climate", "Climate", "Shifts every climate colder or warmer: snow lines, deserts, jungles.",
                       ["Much colder", "Colder", "Normal", "Warmer", "Much warmer"]),
                slider("biome_scale", "Biome size", "How large each stretch of forest, desert or tundra is.",
                       ["Small", "Smaller", "Normal", "Larger", "Large"]),
            ]},
            {"id": "age", "title": "Age", "options": [
                {"key": "era", "type": "choice", "label": "Era", "default": DEFAULTS["era"],
                 "desc": "The age the world is set in: what its peoples know and build, their towns, stores and streets.",
                 "choices": [{"value": k, "label": lab, "desc": desc} for k, lab, desc in ERAS]},
            ]},
            {"id": "places", "title": "Settlements and sites", "options": [
                slider("density", "Settlements", "How close together the towns and villages lie.",
                       ["Sparse", "Sparser", "Normal", "Denser", "Dense"], advanced=False),
                {"key": "kinds", "type": "multi", "label": "Kinds of settlement", "default": DEFAULTS["kinds"], "advanced": True,
                 "desc": "Which kinds of place the peoples build (a kind left out becomes the nearest one allowed).",
                 "choices": [{"value": k, "label": lab} for k, lab in SETTLEMENT_KINDS]},
                slider("lost", "Sites of the lost age", "Vaults, temples, ziggurats and gates left by the precursor peoples.",
                       ["None", "Few", "Normal", "More", "Many"], lo=0.0, hi=2.0, step=0.25, advanced=False),
                {"key": "lost_kinds", "type": "multi", "label": "Kinds of lost-age site", "default": DEFAULTS["lost_kinds"],
                 "advanced": True, "desc": "Which kinds of ancient site stand in the wild.",
                 "choices": [{"value": k, "label": lab} for k, lab in LOST_KINDS]},
                slider("ruins", "Ruins", "Ruined towns, crumbling houses, crypts and watchtowers in the wild.",
                       ["Very few", "Fewer", "Normal", "More", "Many"], lo=0.0, hi=2.0, step=0.25),
                {"key": "hidden", "type": "bool", "label": "The hidden people", "default": True, "advanced": True,
                 "desc": "Heirs of the lost age living in remote valleys, off every map until someone finds them."},
                {"key": "hollow", "type": "choice", "label": "The Hollow", "default": DEFAULTS["hollow"], "advanced": True,
                 "desc": "Alien hives that grow near towns, just out of sight, and take people in the night (18+).",
                 "choices": [{"value": k, "label": lab, "desc": desc} for k, lab, desc in HOLLOW]},
                {"key": "androids", "type": "choice", "label": "Androids", "default": DEFAULTS["androids"], "advanced": False,
                 "desc": "Manufactured people: for sale in the factories of modern cities, worn out in the poor ones, and awake in all of them.",
                 "choices": [{"value": k, "label": lab, "desc": desc} for k, lab, desc in ANDROIDS]},
            ]},
            {"id": "lore", "title": "Lore", "options": [
                # (sentient/world/lore.py: the built-in lore is always written; this adds the language model's on top)
                {"key": "llm_lore", "type": "bool", "label": "Write the lore with the language model",
                 "default": DEFAULTS["llm_lore"], "advanced": False, "probe": "llm",
                 "desc": "While the world is made, the language model set up in Settings (the LLM endpoint) writes new myths, "
                         "legends and histories of its peoples on top of the built-in chronicle - a minute or two more. If the "
                         "endpoint does not answer, the built-in lore is used."},
            ]},
        ],
        "starts": [{"value": k, "label": lab} for k, lab in STARTS],
    }
