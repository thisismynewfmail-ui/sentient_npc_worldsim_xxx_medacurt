"""Block registry shared by the server simulation and the browser client.

Every block has a numeric id (uint16 in chunk storage) plus a per-block meta
byte whose meaning depends on the block shape:

  stairs  : bits0-1 facing (0=N,1=E,2=S,3=W, the side the stairs ascend to),
            bit2 upside-down, bits3-5 corner (0 straight, 1/2 inner: the step
            also runs back along the left/right side, 3/4 outer: only the
            left/right quarter of it) - as seen climbing
  door    : bits0-1 facing, bit2 open, bit3 hinge-right, bit4 upper half,
            bit5 locked (crouch + use; on both halves - see DOOR_LOCKED)
  bed     : bits0-1 facing (towards head), bit2 head part
  slab    : bit0 top half
  log     : bits0-1 axis (0=y,1=x,2=z)
  pipe    : bits0-1 axis
  liquid  : bits0-2 level (0 = source, 1..7 flowing distance), bit3 falling
  layer   : bits0-2 snow layers-1 (0..7)
  crop    : bits0-2 growth stage
  chair/station/furniture : bits0-1 = direction the front faces (a chair: the
            direction the sitter looks)
  ladder/torch/sign/banner/painting : bits0-1 = direction the object faces,
            i.e. away from the wall that supports it (a sign: bit2 standing
            on a post, bit3 hanging from the block above - both lettered on
            both sides; web/js/shapes.js signParts)
  gate/floodgate : bit2 open, bit0 axis for gates
  carpet/wool/neon : colour is in the block id itself
  plate   : (the NPC Display Stand) no meta; its settings live in its tile (sim/display.py)
  kit     : bits0-1 facing, bits2-7 variant (sentient/world/kit.py)
  a cube tagged "build" (a wall, a floor): 0, or how its room side is finished
            - bits0-1 the side that is a room, bits2-7 the finish (FINISHES)

Collision shapes are expressed in local block space [0,1]^3 and must match the
client implementation in web/js/shapes.js exactly.
"""
from . import kit as KIT          # (the kit's table: it imports nothing of the game)

BLOCKS = []
BY_NAME = {}

N, E, S, W = 0, 1, 2, 3
DIRS = [(0, -1), (1, 0), (0, 1), (-1, 0)]  # dx, dz per facing
DOOR_LOCKED = 32                             # door meta bit: locked shut (nobody without the key gets through)


def _add(name, label, **kw):
    bid = len(BLOCKS)
    d = {
        "id": bid,
        "name": name,
        "label": label,
        "shape": "cube",
        "solid": True,        # has collision
        "opaque": True,       # hides neighbour faces / blocks light
        "pass": "opaque",     # render pass: opaque | cutout | blend | none
        "tex": None,
        "hardness": 1.0,
        "tool": None,
        "drops": None,
        "light": 0,
        "tint": None,
        "mat": "stone",
        "color": (128, 128, 128),
        "tags": [],
        "flammable": False,
        "value": 1,
        "climb": False,
        "station": None,
        "replaceable": False,
        "falls": False,
        "damage": 0,
        "container": 0,
        "furniture": None,
    }
    d.update(kw)
    if d["tex"] is None:
        d["tex"] = {"all": name}
    if isinstance(d["tex"], str):
        d["tex"] = {"all": d["tex"]}
    if d["shape"] not in ("cube", "station", "counter_cube"):
        if "opaque" not in kw:
            d["opaque"] = False
    BLOCKS.append(d)
    BY_NAME[name] = d
    return bid


def cube(name, label, tex=None, **kw):
    return _add(name, label, tex=tex, **kw)


# --------------------------------------------------------------------------
# Natural blocks
AIR = _add("air", "Air", shape="none", solid=False, opaque=False, **{"pass": "none"}, hardness=0,
           mat="air", color=(0, 0, 0), replaceable=True)
BEDROCK = cube("bedrock", "Bedrock", hardness=-1, color=(40, 40, 44), tags=["natural"])
STONE = cube("stone", "Stone", hardness=1.5, tool="pickaxe", drops="cobblestone", color=(122, 122, 125), tags=["natural", "stone"])
DEEPSLATE = cube("deepslate", "Deepslate", hardness=3.0, tool="pickaxe", color=(72, 72, 78), tags=["natural", "stone"])
COBBLE = cube("cobblestone", "Cobblestone", hardness=2.0, tool="pickaxe", color=(110, 110, 110), tags=["stone", "build", "poor"])
MOSSY_COBBLE = cube("mossy_cobblestone", "Mossy Cobblestone", hardness=2.0, tool="pickaxe", color=(96, 118, 90), tags=["stone", "build", "old"])
DIRT = cube("dirt", "Dirt", hardness=0.5, tool="shovel", mat="dirt", color=(121, 85, 58), tags=["natural", "soil"])
GRASS = cube("grass", "Grass Block", tex={"top": "grass_top", "bottom": "dirt", "side": "grass_side"},
             hardness=0.6, tool="shovel", drops="dirt", mat="grass", tint="grass", color=(92, 150, 62), tags=["natural", "soil"])
COARSE_DIRT = cube("coarse_dirt", "Coarse Dirt", hardness=0.5, tool="shovel", mat="dirt", color=(110, 80, 56), tags=["natural", "soil"])
PODZOL = cube("podzol", "Podzol", tex={"top": "podzol_top", "bottom": "dirt", "side": "podzol_side"}, hardness=0.5, tool="shovel",
              drops="dirt", mat="dirt", color=(98, 70, 40), tags=["natural", "soil"])
SAND = cube("sand", "Sand", hardness=0.5, tool="shovel", mat="sand", color=(219, 207, 160), falls=True, tags=["natural"])
RED_SAND = cube("red_sand", "Red Sand", hardness=0.5, tool="shovel", mat="sand", color=(190, 102, 33), falls=True, tags=["natural"])
SANDSTONE = cube("sandstone", "Sandstone", tex={"top": "sandstone_top", "bottom": "sandstone_top", "side": "sandstone_side"},
                 hardness=0.8, tool="pickaxe", color=(216, 200, 150), tags=["natural", "stone", "build"])
GRAVEL = cube("gravel", "Gravel", hardness=0.6, tool="shovel", mat="gravel", color=(130, 124, 122), falls=True, tags=["natural", "road"])
CLAY = cube("clay", "Clay", hardness=0.6, tool="shovel", mat="dirt", color=(160, 166, 178), tags=["natural"])
SNOW_BLOCK = cube("snow_block", "Snow Block", hardness=0.2, tool="shovel", mat="snow", color=(240, 246, 250), tags=["natural", "cold"])
ICE = cube("ice", "Ice", hardness=0.5, tool="pickaxe", mat="glass", color=(150, 190, 245), opaque=False, **{"pass": "blend"}, tags=["natural", "cold"])
PACKED_ICE = cube("packed_ice", "Packed Ice", hardness=0.5, tool="pickaxe", mat="glass", color=(140, 180, 240), tags=["natural", "cold"])
SNOW_LAYER = _add("snow_layer", "Snow", shape="layer", solid=True, **{"pass": "opaque"}, tex="snow_block", hardness=0.1,
                  tool="shovel", mat="snow", color=(244, 248, 252), replaceable=True, drops="snowball", tags=["natural", "cold"])
WATER = _add("water", "Water", shape="liquid", solid=False, **{"pass": "blend"}, tex="water", hardness=-1, mat="water",
             color=(48, 92, 200), tint="water", replaceable=True, tags=["natural", "liquid"])
LAVA = _add("lava", "Lava", shape="liquid", solid=False, **{"pass": "opaque"}, tex="lava", hardness=-1, mat="lava",
            color=(220, 90, 20), light=15, replaceable=True, damage=8, tags=["natural", "liquid", "danger"])
OBSIDIAN = cube("obsidian", "Obsidian", hardness=25, tool="pickaxe", color=(28, 20, 40), tags=["natural", "stone", "luxury"])
ASH = cube("ash", "Ash", hardness=0.4, tool="shovel", mat="sand", color=(92, 90, 88), tags=["natural", "blight"])
SCRAP = cube("scrap_heap", "Scrap Heap", hardness=1.5, tool="pickaxe", mat="metal", color=(118, 74, 48), drops="scrap_metal",
             tags=["natural", "blight", "metal"])
SLAG = cube("slag", "Slag", hardness=1.5, tool="pickaxe", color=(58, 50, 46), tags=["natural", "blight"])
MUD = cube("mud", "Mud", hardness=0.5, tool="shovel", mat="dirt", color=(64, 54, 50), tags=["natural", "soil"])
PEAT = cube("peat", "Peat", hardness=0.5, tool="shovel", mat="dirt", color=(56, 42, 30), tags=["natural", "fuel"])
BASALT = cube("basalt", "Basalt", tex={"top": "basalt_top", "bottom": "basalt_top", "side": "basalt_side"}, hardness=1.3,
              tool="pickaxe", color=(78, 78, 84), tags=["natural", "stone"])
GRANITE = cube("granite", "Granite", hardness=1.5, tool="pickaxe", color=(150, 104, 86), tags=["natural", "stone", "build"])
MARBLE = cube("marble", "Marble", hardness=1.5, tool="pickaxe", color=(232, 230, 226), tags=["natural", "stone", "build", "luxury"])
LIMESTONE = cube("limestone", "Limestone", hardness=1.2, tool="pickaxe", color=(206, 198, 176), tags=["natural", "stone", "build"])
COAL_ORE = cube("coal_ore", "Coal Ore", tex="ore:#1d1d1d", hardness=3, tool="pickaxe", drops="coal", color=(100, 100, 100), tags=["ore"])
IRON_ORE = cube("iron_ore", "Iron Ore", tex="ore:#d8a27a", hardness=3, tool="pickaxe", drops="raw_iron", color=(136, 120, 112), tags=["ore"])
COPPER_ORE = cube("copper_ore", "Copper Ore", tex="ore:#c8663a", hardness=3, tool="pickaxe", drops="raw_copper", color=(130, 110, 100), tags=["ore"])
TIN_ORE = cube("tin_ore", "Tin Ore", tex="ore:#c4ccd0", hardness=3, tool="pickaxe", drops="raw_tin", color=(130, 130, 134), tags=["ore"])
GOLD_ORE = cube("gold_ore", "Gold Ore", tex="ore:#f4d03a", hardness=3, tool="pickaxe", drops="raw_gold", color=(140, 130, 100), tags=["ore"])
SILVER_ORE = cube("silver_ore", "Silver Ore", tex="ore:#e8eef2", hardness=3, tool="pickaxe", drops="raw_silver", color=(140, 140, 146), tags=["ore"])
GEM_ORE = cube("gem_ore", "Gem Ore", tex="ore:#3ae07a", hardness=4, tool="pickaxe", drops="raw_gem", color=(110, 140, 120), tags=["ore"])
SALTPETER_ORE = cube("saltpeter_ore", "Saltpeter Ore", tex="ore:#f2f2e6", hardness=2.5, tool="pickaxe", drops="saltpeter", color=(150, 148, 140), tags=["ore"])
SULFUR_ORE = cube("sulfur_ore", "Sulfur Ore", tex="ore:#e6e23a", hardness=2.5, tool="pickaxe", drops="sulfur", color=(150, 146, 100), tags=["ore"])
CRYSTAL = cube("crystal", "Glow Crystal", hardness=1.0, tool="pickaxe", mat="glass", light=10, color=(150, 120, 230), opaque=False,
               **{"pass": "cutout"}, drops="crystal_shard", tags=["natural", "luxury"])
FARMLAND = _add("farmland", "Farmland", shape="farmland", opaque=False, tex={"top": "farmland_top", "bottom": "dirt", "side": "dirt"},
                hardness=0.6, tool="shovel", drops="dirt", mat="dirt", color=(92, 60, 38), tags=["soil", "farm"])
PATH = _add("path", "Dirt Path", shape="farmland", opaque=False, tex={"top": "path_top", "bottom": "dirt", "side": "path_side"},
            hardness=0.6, tool="shovel", drops="dirt", mat="dirt", color=(148, 122, 72), tags=["road"])
DRY_GRASS = cube("dry_grass", "Dry Grass", tex={"top": "dry_grass_top", "bottom": "dirt", "side": "dry_grass_side"}, hardness=0.6,
                 tool="shovel", drops="dirt", mat="grass", color=(170, 160, 90), tags=["natural", "soil"])
CRACKED_EARTH = cube("cracked_earth", "Cracked Earth", hardness=0.8, tool="shovel", mat="dirt", color=(120, 96, 76), tags=["natural", "blight"])
MOSS = cube("moss_block", "Moss", hardness=0.3, tool="hoe", mat="grass", color=(84, 110, 50), tags=["natural"])
MYCELIUM = cube("mycelium", "Mycelium", tex={"top": "mycelium_top", "bottom": "dirt", "side": "mycelium_side"}, hardness=0.6,
                tool="shovel", drops="dirt", mat="grass", color=(110, 96, 110), tags=["natural"])
TERRACOTTA = cube("terracotta", "Terracotta", tex="terracotta:#a05a3c", hardness=1.25, tool="pickaxe", color=(160, 90, 60), tags=["build"])
BONE_BLOCK = cube("bone_block", "Fossil Bone", tex={"top": "bone_top", "bottom": "bone_top", "side": "bone_side"}, hardness=2,
                  tool="pickaxe", drops="bone", color=(226, 222, 200), tags=["natural"])

# --------------------------------------------------------------------------
# Wood & plants
WOODS = ["oak", "birch", "pine", "jungle", "acacia", "dark", "dead"]
WOOD_COLORS = {"oak": (160, 130, 80), "birch": (200, 186, 130), "pine": (110, 80, 50), "jungle": (160, 112, 76),
               "acacia": (170, 92, 50), "dark": (70, 46, 26), "dead": (110, 100, 90)}
LOG = {}
for _w in WOODS:
    LOG[_w] = _add("log_" + _w, _w.capitalize() + " Log", tex={"top": "log_top:" + _w, "bottom": "log_top:" + _w, "side": "log_side:" + _w},
                   hardness=2.0, tool="axe", mat="wood", color=WOOD_COLORS[_w], flammable=True, tags=["wood", "log", "natural"])
LEAVES = {}
for _w in ["oak", "birch", "pine", "jungle", "acacia", "dark", "blossom", "autumn"]:
    LEAVES[_w] = _add("leaves_" + _w, _w.capitalize() + " Leaves", shape="cube", solid=True, opaque=False, **{"pass": "cutout"},
                      tex="leaves:" + _w, hardness=0.2, tool="shears", mat="leaves", tint=None if _w in ("blossom", "autumn") else "foliage",
                      color=(60, 110, 40) if _w != "blossom" else (240, 170, 200), flammable=True, drops="leaf_litter",
                      tags=["leaves", "natural", "foliage"])
PLANKS = {}
for _w in ["oak", "birch", "pine", "jungle", "acacia", "dark"]:
    PLANKS[_w] = cube("planks_" + _w, _w.capitalize() + " Planks", tex="planks:" + _w, hardness=2.0, tool="axe", mat="wood",
                      color=WOOD_COLORS[_w], flammable=True, tags=["wood", "build"])

TALL_GRASS = _add("tall_grass", "Tall Grass", shape="cross", solid=False, **{"pass": "cutout"}, hardness=0, mat="plant",
                  tint="grass", color=(90, 140, 60), replaceable=True, drops="seeds_grass", tags=["plant", "foliage", "cover"])
FERN = _add("fern", "Fern", shape="cross", solid=False, **{"pass": "cutout"}, hardness=0, mat="plant", tint="grass",
            color=(80, 130, 60), replaceable=True, drops=None, tags=["plant", "foliage", "cover"])
DEAD_BUSH = _add("dead_bush", "Dead Bush", shape="cross", solid=False, **{"pass": "cutout"}, hardness=0, mat="plant",
                 color=(130, 100, 60), replaceable=True, drops="stick", tags=["plant"])
CACTUS = _add("cactus", "Cactus", shape="cactus", **{"pass": "cutout"}, tex={"top": "cactus_top", "bottom": "cactus_top", "side": "cactus_side"},
              hardness=0.4, mat="plant", color=(60, 130, 50), damage=1, tags=["plant"])
FLOWER = _add("flower", "Flower", shape="cross", solid=False, **{"pass": "cutout"}, tex="flower", hardness=0, mat="plant",
              color=(220, 80, 120), replaceable=True, drops="flower", tags=["plant", "flower", "genome", "beauty"])
MUSHROOM_RED = _add("mushroom_red", "Red Mushroom", shape="cross", solid=False, **{"pass": "cutout"}, hardness=0, mat="plant",
                    color=(200, 40, 40), drops="mushroom_red", tags=["plant", "food"])
MUSHROOM_BROWN = _add("mushroom_brown", "Brown Mushroom", shape="cross", solid=False, **{"pass": "cutout"}, hardness=0,
                      mat="plant", color=(150, 110, 80), drops="mushroom_brown", tags=["plant", "food"])
GLOW_MUSHROOM = _add("glow_mushroom", "Glow Mushroom", shape="cross", solid=False, **{"pass": "cutout"}, hardness=0,
                     mat="plant", light=9, color=(80, 220, 220), drops="glow_mushroom", tags=["plant"])
SUGARCANE = _add("sugarcane", "Sugarcane", shape="cross", solid=False, **{"pass": "cutout"}, hardness=0, mat="plant",
                 tint="grass", color=(120, 180, 90), drops="sugarcane", tags=["plant", "crop"])
REEDS = _add("reeds", "Reeds", shape="cross", solid=False, **{"pass": "cutout"}, hardness=0, mat="plant", color=(120, 140, 70),
             replaceable=True, drops="reed", tags=["plant", "cover"])
LILY_PAD = _add("lily_pad", "Lily Pad", shape="lily", solid=False, **{"pass": "cutout"}, hardness=0, mat="plant",
                color=(40, 120, 40), drops="lily_pad", tags=["plant"])
VINE = _add("vine", "Vine", shape="vine", solid=False, **{"pass": "cutout"}, hardness=0.2, mat="plant", tint="foliage",
            color=(60, 110, 40), climb=True, replaceable=True, drops="vine", tags=["plant"])
SAPLING = _add("sapling", "Sapling", shape="cross", solid=False, **{"pass": "cutout"}, hardness=0, mat="plant",
               color=(70, 140, 50), drops="sapling", tags=["plant", "genome"])
BERRY_BUSH = _add("berry_bush", "Berry Bush", shape="cross", solid=False, **{"pass": "cutout"}, hardness=0.2, mat="plant",
                  color=(60, 100, 50), drops="berries", tags=["plant", "food", "cover"])
CROPS = {}
for _c, _col in [("wheat", (210, 190, 90)), ("carrot", (230, 120, 40)), ("potato", (190, 160, 90)), ("flax", (110, 140, 220)),
                 ("cabbage", (110, 180, 80)), ("grape", (100, 50, 120)), ("hops", (130, 190, 80)), ("cotton", (240, 240, 240)),
                 ("barley", (200, 180, 100)), ("tomato", (220, 50, 40)), ("coffee", (110, 60, 40)), ("tobacco", (140, 150, 70))]:
    CROPS[_c] = _add("crop_" + _c, _c.capitalize() + " Crop", shape="crop", solid=False, **{"pass": "cutout"}, tex="crop:" + _c,
                     hardness=0, mat="plant", color=_col, drops=_c, tags=["plant", "crop", "genome"])
PUMPKIN = cube("pumpkin", "Pumpkin", tex={"top": "pumpkin_top", "bottom": "pumpkin_top", "side": "pumpkin_side"}, hardness=1,
               tool="axe", mat="plant", color=(220, 130, 30), drops="pumpkin", tags=["plant", "food"])
MELON = cube("melon", "Melon", tex={"top": "melon_top", "bottom": "melon_top", "side": "melon_side"}, hardness=1, tool="axe",
             mat="plant", color=(110, 160, 40), drops="melon_slice", tags=["plant", "food"])
HAY = cube("hay_bale", "Hay Bale", tex={"top": "hay_top", "bottom": "hay_top", "side": "hay_side"}, hardness=0.5, mat="plant",
           color=(200, 170, 60), flammable=True, tags=["farm"])
BEEHIVE = cube("beehive", "Beehive", tex={"top": "beehive_top", "bottom": "beehive_top", "side": "beehive_side", "front": "beehive_front"},
               hardness=0.6, tool="axe", mat="wood", color=(200, 160, 80), tags=["farm", "bees"])

# --------------------------------------------------------------------------
# Construction materials
STONE_BRICKS = cube("stone_bricks", "Stone Bricks", hardness=1.5, tool="pickaxe", color=(120, 120, 122), tags=["stone", "build", "mid"])
MOSSY_STONE_BRICKS = cube("mossy_stone_bricks", "Mossy Stone Bricks", hardness=1.5, tool="pickaxe", color=(105, 120, 95), tags=["stone", "build", "old"])
CRACKED_STONE_BRICKS = cube("cracked_stone_bricks", "Cracked Stone Bricks", hardness=1.5, tool="pickaxe", color=(110, 110, 110), tags=["stone", "build", "poor", "old"])
BRICKS = cube("bricks", "Bricks", hardness=2.0, tool="pickaxe", color=(150, 80, 66), tags=["build", "mid"])
DIRTY_BRICKS = cube("dirty_bricks", "Sooty Bricks", hardness=2.0, tool="pickaxe", color=(90, 60, 54), tags=["build", "poor", "industrial"])
PLASTER = {}
for _p, _col in [("white", (232, 228, 218)), ("cream", (226, 208, 170)), ("ochre", (204, 160, 90)), ("rose", (210, 160, 150)),
                 ("sky", (170, 196, 214)), ("sage", (170, 190, 150)), ("dirty", (170, 160, 140))]:
    PLASTER[_p] = cube("plaster_" + _p, _p.capitalize() + " Plaster", tex="plaster:" + _p, hardness=1.0, tool="pickaxe",
                       color=_col, tags=["build", "plaster"] + (["poor"] if _p == "dirty" else ["mid"]))
TIMBER = cube("timber_frame", "Timber Frame", hardness=1.5, tool="axe", mat="wood", color=(200, 190, 170), tags=["build", "rustic"])
TIMBER_X = cube("timber_cross", "Timber Cross Frame", hardness=1.5, tool="axe", mat="wood", color=(190, 180, 160), tags=["build", "rustic"])
CONCRETE = {}
for _c, _col in [("white", (220, 222, 222)), ("gray", (128, 130, 132)), ("dark", (60, 62, 66)), ("stained", (110, 106, 96)),
                 ("beige", (200, 186, 160)), ("blue", (60, 80, 130)), ("red", (150, 50, 46))]:
    CONCRETE[_c] = cube("concrete_" + _c, _c.capitalize() + " Concrete", tex="concrete:" + _c, hardness=1.8, tool="pickaxe",
                        color=_col, tags=["build", "modern"] + (["poor"] if _c == "stained" else []))
ASPHALT = cube("asphalt", "Asphalt", hardness=1.5, tool="pickaxe", color=(44, 44, 48), tags=["road", "modern"])
ASPHALT_YELLOW = cube("asphalt_line_yellow", "Road Line (Yellow)", tex="asphalt_line:#e8c020", hardness=1.5, tool="pickaxe", color=(60, 58, 40), tags=["road", "modern"])
ASPHALT_WHITE = cube("asphalt_line_white", "Road Line (White)", tex="asphalt_line:#e8e8e8", hardness=1.5, tool="pickaxe", color=(70, 70, 72), tags=["road", "modern"])
SIDEWALK = cube("sidewalk", "Sidewalk", hardness=1.5, tool="pickaxe", color=(170, 170, 168), tags=["road", "modern"])
COBBLE_ROAD = cube("cobble_road", "Cobbled Road", hardness=2.0, tool="pickaxe", color=(120, 116, 110), tags=["road"])
GLASS = cube("glass", "Glass", hardness=0.3, mat="glass", opaque=False, **{"pass": "cutout"}, color=(200, 230, 240), drops=None, tags=["build", "glass"])
GLASS_TINTED = cube("glass_tinted", "Tinted Glass", hardness=0.3, mat="glass", opaque=False, **{"pass": "blend"}, color=(50, 60, 70), drops=None, tags=["build", "glass", "modern"])
GLASS_BLUE = cube("glass_blue", "Office Glass", hardness=0.3, mat="glass", opaque=False, **{"pass": "blend"}, color=(90, 150, 190), drops=None, tags=["build", "glass", "modern"])
WINDOW = cube("window_frame", "Framed Window", hardness=0.5, mat="glass", opaque=False, **{"pass": "cutout"}, color=(190, 210, 220), drops=None, tags=["build", "glass", "rustic"])
STAINED_GLASS = cube("stained_glass", "Stained Glass", hardness=0.3, mat="glass", opaque=False, **{"pass": "blend"}, color=(170, 80, 160), drops=None, tags=["build", "glass", "luxury", "holy"])
IRON_BLOCK = cube("iron_block", "Iron Block", hardness=5, tool="pickaxe", mat="metal", color=(200, 200, 204), tags=["metal", "build"])
RUSTED_IRON = cube("rusted_iron", "Rusted Iron", hardness=4, tool="pickaxe", mat="metal", color=(130, 74, 44), tags=["metal", "build", "poor", "industrial"])
COPPER_BLOCK = cube("copper_block", "Copper Block", hardness=3, tool="pickaxe", mat="metal", color=(190, 110, 70), tags=["metal", "build"])
OXIDIZED_COPPER = cube("oxidized_copper", "Verdigris Copper", hardness=3, tool="pickaxe", mat="metal", color=(80, 160, 130), tags=["metal", "build", "old"])
BRASS_BLOCK = cube("brass_block", "Brass Block", hardness=3, tool="pickaxe", mat="metal", color=(200, 170, 80), tags=["metal", "build", "luxury", "industrial"])
METAL_PLATE = cube("metal_plate", "Riveted Plate", hardness=4, tool="pickaxe", mat="metal", color=(110, 114, 120), tags=["metal", "build", "industrial"])
METAL_GRATE = cube("metal_grate", "Metal Grate", hardness=3, tool="pickaxe", mat="metal", opaque=False, **{"pass": "cutout"}, color=(90, 92, 96), tags=["metal", "industrial"])
STEEL_BEAM = cube("steel_beam", "Steel Beam", tex={"top": "steel_beam_end", "bottom": "steel_beam_end", "side": "steel_beam"}, hardness=5,
                  tool="pickaxe", mat="metal", color=(80, 84, 90), tags=["metal", "build", "industrial", "modern"])
GEAR_BLOCK = cube("gear_block", "Gearwork", hardness=4, tool="pickaxe", mat="metal", color=(150, 120, 70), tags=["metal", "industrial", "mechanical"])
PIPE = _add("pipe", "Pipe", shape="pipe", **{"pass": "opaque"}, tex={"all": "pipe_side", "top": "pipe_end", "bottom": "pipe_end"}, hardness=3,
            tool="pickaxe", mat="metal", color=(120, 90, 60), tags=["metal", "industrial"])
BOILER = cube("boiler", "Boiler", tex={"top": "boiler_top", "bottom": "boiler_top", "side": "boiler_side", "front": "boiler_front"},
              hardness=4, tool="pickaxe", mat="metal", light=6, color=(110, 70, 50), tags=["metal", "industrial", "mechanical"])
SMOKESTACK = cube("smokestack", "Smokestack", hardness=2, tool="pickaxe", color=(100, 60, 50), tags=["build", "industrial"])
THATCH = cube("thatch", "Thatch", hardness=0.5, tool="axe", mat="plant", color=(190, 160, 80), flammable=True, tags=["roof", "rustic", "poor"])
ROOF = {}
for _r, _col in [("red", (160, 60, 46)), ("slate", (64, 70, 82)), ("shingle", (84, 58, 40)), ("tin", (150, 154, 158)),
                 ("green", (70, 130, 100)), ("blue", (50, 76, 120)), ("terracotta", (190, 100, 60))]:
    ROOF[_r] = cube("roof_" + _r, _r.capitalize() + " Roofing", tex="roof:" + _r, hardness=1.5, tool="pickaxe", color=_col, tags=["roof", "build"])
WOOL = {}
WOOL_COLORS = [("white", (234, 236, 236)), ("red", (160, 39, 34)), ("blue", (53, 57, 157)), ("green", (84, 109, 27)),
               ("yellow", (248, 197, 39)), ("black", (20, 21, 25)), ("purple", (121, 42, 172)), ("brown", (114, 71, 40)),
               ("orange", (240, 118, 19)), ("pink", (237, 141, 172)), ("cyan", (21, 137, 145)), ("gray", (62, 68, 71))]
for _c, _col in WOOL_COLORS:
    WOOL[_c] = cube("wool_" + _c, _c.capitalize() + " Wool", tex="wool:" + "#%02x%02x%02x" % _col, hardness=0.8, tool="shears",
                    mat="cloth", color=_col, flammable=True, tags=["cloth", "build", "decor"])
CARPET = {}
for _c, _col in WOOL_COLORS:
    CARPET[_c] = _add("carpet_" + _c, _c.capitalize() + " Carpet", shape="carpet", tex="wool:" + "#%02x%02x%02x" % _col,
                      hardness=0.1, mat="cloth", color=_col, flammable=True, tags=["decor", "cloth", "furniture"])
MARBLE_TILES = cube("marble_tiles", "Marble Tiles", hardness=1.5, tool="pickaxe", color=(226, 224, 220), tags=["floor", "luxury"])
CHECKER = cube("checker_tiles", "Checkered Tiles", hardness=1.5, tool="pickaxe", color=(130, 130, 130), tags=["floor", "mid"])
CERAMIC = cube("ceramic_tiles", "Ceramic Tiles", hardness=1.5, tool="pickaxe", color=(220, 230, 232), tags=["floor", "modern"])
PARQUET = cube("parquet", "Parquet Floor", hardness=2, tool="axe", mat="wood", color=(150, 100, 60), tags=["floor", "luxury", "wood"])
SANDSTONE_BRICKS = cube("sandstone_bricks", "Sandstone Bricks", hardness=1.0, tool="pickaxe", color=(214, 196, 146), tags=["build", "stone"])
ADOBE = cube("adobe", "Adobe", hardness=1.0, tool="pickaxe", mat="dirt", color=(190, 150, 110), tags=["build", "rustic"])
COLUMN = cube("column_marble", "Marble Column", tex={"top": "column_top", "bottom": "column_top", "side": "column_side"},
              hardness=1.5, tool="pickaxe", color=(236, 234, 228), tags=["build", "luxury"])
GOLD_BLOCK = cube("gold_block", "Gold Block", hardness=3, tool="pickaxe", mat="metal", color=(246, 208, 60), tags=["metal", "luxury"])
POLISHED_GRANITE = cube("polished_granite", "Polished Granite", hardness=1.5, tool="pickaxe", color=(160, 110, 90), tags=["build", "luxury"])
TERRAZZO = cube("terrazzo", "Terrazzo", hardness=1.5, tool="pickaxe", color=(210, 206, 200), tags=["floor", "modern"])
NEON = {}
for _c, _col in [("pink", (255, 80, 200)), ("cyan", (60, 240, 255)), ("green", (90, 255, 120)), ("amber", (255, 190, 60))]:
    NEON[_c] = cube("neon_" + _c, _c.capitalize() + " Neon", tex="neon:" + "#%02x%02x%02x" % _col, hardness=0.5, mat="glass",
                    light=11, color=_col, tags=["decor", "modern", "light"])
LAMP_BLOCK = cube("lamp_block", "Lamp", hardness=0.5, mat="glass", light=15, color=(250, 230, 170), tags=["light", "decor"])
TORCH = _add("torch", "Torch", shape="torch", solid=False, **{"pass": "cutout"}, hardness=0, mat="wood", light=13,
             color=(250, 200, 100), tags=["light"])
LANTERN = _add("lantern", "Lantern", shape="lantern", solid=False, **{"pass": "cutout"}, hardness=0.5, mat="metal", light=14,
               color=(240, 190, 100), tags=["light", "decor"])
STREET_LAMP = _add("street_lamp", "Street Lamp", shape="lamp_post", **{"pass": "cutout"}, tex={"all": "lamp_post", "top": "lamp_top"},
                   hardness=2, tool="pickaxe", mat="metal", light=15, color=(60, 60, 60), tags=["light", "road"])
CANDLE = _add("candle", "Candle", shape="candle", solid=False, **{"pass": "cutout"}, hardness=0, mat="cloth", light=7,
              color=(240, 230, 200), tags=["light", "decor"])
BRAZIER = _add("brazier", "Brazier", shape="brazier", **{"pass": "cutout"}, hardness=2, tool="pickaxe", mat="metal", light=14,
               color=(90, 70, 60), damage=2, tags=["light", "decor"])

# Shaped building pieces
SLAB = {}
for _m, _t, _col, _tool, _mat in [("stone", "stone_bricks", (120, 120, 122), "pickaxe", "stone"),
                                  ("cobble", "cobblestone", (110, 110, 110), "pickaxe", "stone"),
                                  ("oak", "planks:oak", (160, 130, 80), "axe", "wood"),
                                  ("dark", "planks:dark", (70, 46, 26), "axe", "wood"),
                                  ("brick", "bricks", (150, 80, 66), "pickaxe", "stone"),
                                  ("concrete", "concrete:gray", (128, 130, 132), "pickaxe", "stone"),
                                  ("sandstone", "sandstone_top", (216, 200, 150), "pickaxe", "stone"),
                                  ("marble", "marble_tiles", (226, 224, 220), "pickaxe", "stone")]:
    SLAB[_m] = _add("slab_" + _m, _m.capitalize() + " Slab", shape="slab", **{"pass": "opaque"}, tex=_t, hardness=1.5,
                    tool=_tool, mat=_mat, color=_col, tags=["build", "slab"])
STAIRS = {}
for _m, _t, _col, _tool, _mat in [("stone", "stone_bricks", (120, 120, 122), "pickaxe", "stone"),
                                  ("cobble", "cobblestone", (110, 110, 110), "pickaxe", "stone"),
                                  ("oak", "planks:oak", (160, 130, 80), "axe", "wood"),
                                  ("dark", "planks:dark", (70, 46, 26), "axe", "wood"),
                                  ("brick", "bricks", (150, 80, 66), "pickaxe", "stone"),
                                  ("concrete", "concrete:gray", (128, 130, 132), "pickaxe", "stone"),
                                  ("sandstone", "sandstone_top", (216, 200, 150), "pickaxe", "stone"),
                                  ("marble", "marble_tiles", (226, 224, 220), "pickaxe", "stone"),
                                  ("red", "roof:red", (160, 60, 46), "pickaxe", "stone"),
                                  ("slate", "roof:slate", (64, 70, 82), "pickaxe", "stone"),
                                  ("shingle", "roof:shingle", (84, 58, 40), "axe", "wood"),
                                  ("thatch", "thatch", (190, 160, 80), "axe", "plant"),
                                  ("tin", "roof:tin", (150, 154, 158), "pickaxe", "metal"),
                                  ("green", "roof:green", (70, 130, 100), "pickaxe", "stone"),
                                  ("blue", "roof:blue", (50, 76, 120), "pickaxe", "stone"),
                                  ("terracotta", "roof:terracotta", (190, 100, 60), "pickaxe", "stone")]:
    STAIRS[_m] = _add("stairs_" + _m, _m.capitalize() + " Stairs", shape="stairs", **{"pass": "opaque"}, tex=_t, hardness=1.5,
                      tool=_tool, mat=_mat, color=_col, tags=["build", "stairs"])
FENCE = {}
for _m, _t, _col in [("oak", "planks:oak", (160, 130, 80)), ("dark", "planks:dark", (70, 46, 26)), ("birch", "planks:birch", (200, 186, 130))]:
    FENCE[_m] = _add("fence_" + _m, _m.capitalize() + " Fence", shape="fence", **{"pass": "opaque"}, tex=_t, hardness=2, tool="axe",
                     mat="wood", color=_col, flammable=True, tags=["fence", "build"])
FENCE_GATE = _add("fence_gate", "Fence Gate", shape="gate", **{"pass": "opaque"}, tex="planks:oak", hardness=2, tool="axe",
                  mat="wood", color=(160, 130, 80), tags=["fence", "door"])
STONE_WALL = _add("stone_wall", "Stone Wall", shape="wall", **{"pass": "opaque"}, tex="cobblestone", hardness=2, tool="pickaxe",
                  color=(110, 110, 110), tags=["fence", "build"])
IRON_BARS = _add("iron_bars", "Iron Railing", shape="pane", **{"pass": "cutout"}, tex="iron_bars", hardness=5, tool="pickaxe",
                 mat="metal", color=(80, 80, 84), tags=["fence", "metal"])
CHAIN = _add("chain", "Chain", shape="chain", solid=False, **{"pass": "cutout"}, hardness=3, tool="pickaxe", mat="metal",
             color=(60, 60, 66), tags=["decor", "metal", "industrial"])
LADDER = _add("ladder", "Ladder", shape="ladder", **{"pass": "cutout"}, hardness=0.4, tool="axe", mat="wood", climb=True,
              color=(150, 110, 60), tags=["climb"])
DOOR = {}
for _m, _col, _mat in [("wood", (150, 110, 70), "wood"), ("dark", (70, 46, 26), "wood"), ("iron", (190, 190, 194), "metal"),
                       ("glass", (180, 210, 220), "glass"), ("rusty", (120, 70, 44), "metal")]:
    DOOR[_m] = _add("door_" + _m, _m.capitalize() + " Door", shape="door", **{"pass": "cutout"},
                    tex={"all": "door_" + _m + "_lower", "top": "door_" + _m + "_upper"}, hardness=3,
                    tool="axe" if _mat == "wood" else "pickaxe", mat=_mat, color=_col, tags=["door"])
FLOODGATE = _add("floodgate", "Floodgate", shape="floodgate", **{"pass": "opaque"}, opaque=True,
                 tex={"all": "floodgate_side", "top": "floodgate_top"}, hardness=5, tool="pickaxe", mat="metal",
                 color=(90, 96, 104), tags=["water", "mechanical", "industrial"])
SIGN = _add("sign", "Sign", shape="sign", solid=False, **{"pass": "cutout"}, tex="planks:oak", hardness=1, tool="axe",
            mat="wood", color=(160, 130, 80), tags=["decor", "text"])

# --------------------------------------------------------------------------
# Furniture
BED = {}
for _c, _col in [("red", (160, 39, 34)), ("blue", (53, 57, 157)), ("white", (230, 230, 230)), ("straw", (190, 160, 80)),
                 ("green", (84, 109, 27)), ("purple", (121, 42, 172))]:
    BED[_c] = _add("bed_" + _c, _c.capitalize() + " Bed", shape="bed", **{"pass": "opaque"}, tex={"all": "bed:" + _c},
                   hardness=0.5, mat="cloth", color=_col, furniture="bed", tags=["furniture", "bed"] + (["poor"] if _c == "straw" else []))
TABLE = _add("table", "Table", shape="table", **{"pass": "opaque"}, tex="planks:oak", hardness=2, tool="axe", mat="wood",
             color=(160, 130, 80), furniture="table", tags=["furniture"])
TABLE_FANCY = _add("table_fancy", "Fine Table", shape="table", **{"pass": "opaque"}, tex={"all": "planks:dark", "top": "table_cloth"},
                   hardness=2, tool="axe", mat="wood", color=(220, 220, 210), furniture="table", tags=["furniture", "luxury"])
CHAIR = _add("chair", "Chair", shape="chair", **{"pass": "opaque"}, tex="planks:oak", hardness=1.5, tool="axe", mat="wood",
             color=(160, 130, 80), furniture="seat", tags=["furniture", "seat"])
CHAIR_FANCY = _add("chair_fancy", "Upholstered Chair", shape="chair", **{"pass": "opaque"},
                   tex={"all": "planks:dark", "top": "wool:#a02722"}, hardness=1.5, tool="axe", mat="wood",
                   color=(140, 40, 40), furniture="seat", tags=["furniture", "seat", "luxury"])
STOOL = _add("stool", "Stool", shape="stool", **{"pass": "opaque"}, tex="planks:pine", hardness=1, tool="axe", mat="wood",
             color=(110, 80, 50), furniture="seat", tags=["furniture", "seat", "poor"])
BENCH = _add("bench", "Bench", shape="bench", **{"pass": "opaque"}, tex="planks:oak", hardness=1.5, tool="axe", mat="wood",
             color=(160, 130, 80), furniture="seat", tags=["furniture", "seat"])
PEW = _add("pew", "Pew", shape="pew", **{"pass": "opaque"}, tex="planks:dark", hardness=1.5, tool="axe", mat="wood",
           color=(70, 46, 26), furniture="seat", tags=["furniture", "seat", "holy"])
SOFA = _add("sofa", "Sofa", shape="sofa", **{"pass": "opaque"}, tex="sofa", hardness=1, mat="cloth", color=(90, 60, 110),
            furniture="seat", tags=["furniture", "seat", "comfort"])
COUNTER = cube("counter", "Kitchen Counter", tex={"top": "counter_top", "bottom": "planks:oak", "side": "counter_side", "front": "counter_front"},
               hardness=2, tool="axe", mat="wood", color=(180, 170, 150), furniture="counter", tags=["furniture"])
SHOP_COUNTER = cube("shop_counter", "Shop Counter", tex={"top": "planks:dark", "bottom": "planks:dark", "side": "shop_counter_side"},
                    hardness=2, tool="axe", mat="wood", color=(100, 70, 40), furniture="counter", tags=["furniture", "shop"])
DESK = cube("desk", "Desk", tex={"top": "desk_top", "bottom": "planks:dark", "side": "desk_side"}, hardness=2, tool="axe",
            mat="wood", color=(100, 70, 40), furniture="desk", tags=["furniture", "work"])
BOOKSHELF = cube("bookshelf", "Bookshelf", tex={"top": "planks:oak", "bottom": "planks:oak", "side": "bookshelf"}, hardness=1.5,
                 tool="axe", mat="wood", color=(130, 90, 50), drops="book", furniture="bookshelf", tags=["furniture", "knowledge"])
WARDROBE = cube("wardrobe", "Wardrobe", tex={"top": "planks:dark", "bottom": "planks:dark", "side": "planks:dark", "front": "wardrobe_front"},
                hardness=2, tool="axe", mat="wood", color=(80, 56, 34), container=18, furniture="wardrobe", tags=["furniture", "storage", "clothing"])
DRESSER = cube("dresser", "Dresser", tex={"top": "planks:oak", "bottom": "planks:oak", "side": "planks:oak", "front": "dresser_front"},
               hardness=2, tool="axe", mat="wood", color=(150, 110, 70), container=12, furniture="wardrobe", tags=["furniture", "storage", "clothing"])
CHEST = _add("chest", "Chest", shape="chest", **{"pass": "opaque"}, tex={"all": "chest_side", "top": "chest_top", "front": "chest_front"},
             hardness=2.5, tool="axe", mat="wood", color=(150, 100, 50), container=27, furniture="storage", tags=["furniture", "storage"])
BARREL = cube("barrel", "Barrel", tex={"top": "barrel_top", "bottom": "barrel_top", "side": "barrel_side"}, hardness=2.5,
              tool="axe", mat="wood", color=(120, 80, 50), container=18, furniture="storage", tags=["furniture", "storage"])
CRATE = cube("crate", "Crate", hardness=2, tool="axe", mat="wood", color=(170, 130, 80), container=18, furniture="storage", tags=["furniture", "storage", "poor"])
KEG = cube("keg", "Keg", tex={"top": "barrel_top", "bottom": "barrel_top", "side": "barrel_side", "front": "keg_front"}, hardness=2.5,
           tool="axe", mat="wood", color=(120, 80, 50), furniture="keg", tags=["furniture", "drink"])
STOVE = cube("stove", "Stove", tex={"top": "stove_top", "bottom": "iron_block", "side": "stove_side", "front": "stove_front"},
             hardness=3, tool="pickaxe", mat="metal", light=5, color=(50, 50, 54), furniture="stove", tags=["furniture", "cook"])
FIREPLACE = cube("fireplace", "Fireplace", tex={"top": "bricks", "bottom": "bricks", "side": "bricks", "front": "fireplace_front"},
                 hardness=2, tool="pickaxe", light=13, color=(150, 80, 66), furniture="fireplace", tags=["furniture", "warmth"])
SINK = cube("sink", "Sink", tex={"top": "sink_top", "bottom": "counter_side", "side": "counter_side", "front": "counter_front"},
            hardness=2, tool="pickaxe", color=(220, 220, 220), furniture="sink", tags=["furniture", "water", "hygiene"])
TOILET = _add("toilet", "Toilet", shape="toilet", **{"pass": "opaque"}, tex="porcelain", hardness=1.5, tool="pickaxe",
              color=(240, 240, 240), furniture="toilet", tags=["furniture", "hygiene"])
OUTHOUSE_SEAT = cube("outhouse_seat", "Privy Seat", tex={"top": "privy_top", "bottom": "planks:pine", "side": "planks:pine"},
                     hardness=1, tool="axe", mat="wood", color=(110, 80, 50), furniture="toilet", tags=["furniture", "hygiene", "poor"])
BATHTUB = _add("bathtub", "Bathtub", shape="bathtub", **{"pass": "opaque"}, tex={"all": "porcelain", "top": "bathtub_top"},
               hardness=1.5, tool="pickaxe", color=(240, 240, 240), furniture="bath", tags=["furniture", "hygiene", "luxury"])
WASH_TUB = cube("wash_tub", "Wash Tub", tex={"top": "washtub_top", "bottom": "barrel_top", "side": "barrel_side"}, hardness=1,
                tool="axe", mat="wood", color=(120, 90, 60), furniture="bath", tags=["furniture", "hygiene", "poor"])
PAINTING = _add("painting", "Painting", shape="painting", solid=False, **{"pass": "cutout"}, tex="painting", hardness=0.5,
                mat="cloth", color=(170, 140, 90), furniture="art", tags=["decor", "beauty", "luxury"])
POTTED_PLANT = _add("potted_plant", "Potted Plant", shape="potted", **{"pass": "cutout"}, tex="potted_plant", hardness=0.3,
                    mat="plant", color=(80, 140, 60), furniture="decor", tags=["decor", "beauty"])
CLOCK = cube("clock", "Grandfather Clock", tex={"top": "planks:dark", "bottom": "planks:dark", "side": "planks:dark", "front": "clock_front"},
             hardness=2, tool="axe", mat="wood", color=(80, 56, 34), furniture="decor", tags=["decor", "luxury", "mechanical"])
TERMINAL = cube("terminal", "Terminal", tex={"top": "metal_plate", "bottom": "metal_plate", "side": "terminal_side", "front": "terminal_front"},
                hardness=2, tool="pickaxe", mat="metal", light=7, color=(40, 60, 50), furniture="terminal", tags=["furniture", "modern", "knowledge"])
VENDING = cube("vending_machine", "Vending Machine", tex={"top": "metal_plate", "bottom": "metal_plate", "side": "vending_side", "front": "vending_front"},
               hardness=3, tool="pickaxe", mat="metal", light=8, color=(170, 40, 40), furniture="vendor", tags=["modern", "shop"])
CASH_REGISTER = cube("cash_register", "Register", tex={"top": "register_top", "bottom": "planks:dark", "side": "register_side", "front": "register_front"},
                     hardness=2, tool="pickaxe", mat="metal", color=(120, 110, 80), furniture="register", tags=["shop"])
THRONE = cube("throne", "Throne", tex={"top": "wool:#a02722", "bottom": "gold_block", "side": "throne_side", "front": "throne_front"},
              hardness=4, tool="pickaxe", mat="metal", color=(200, 160, 60), furniture="seat", tags=["luxury", "noble", "seat"])
ALTAR = cube("altar", "Altar", tex={"top": "altar_top", "bottom": "marble", "side": "altar_side"}, hardness=3, tool="pickaxe",
             light=4, color=(230, 220, 200), furniture="altar", tags=["holy"])
LECTERN = cube("lectern", "Lectern", tex={"top": "lectern_top", "bottom": "planks:oak", "side": "planks:oak"}, hardness=1.5,
               tool="axe", mat="wood", color=(160, 130, 80), furniture="lectern", tags=["knowledge", "holy"])
WELL = cube("well", "Well", tex={"top": "well_top", "bottom": "cobblestone", "side": "cobblestone"}, hardness=3, tool="pickaxe",
            color=(110, 110, 110), furniture="water_source", tags=["water", "civic"])
FOUNTAIN = cube("fountain", "Fountain", tex={"top": "fountain_top", "bottom": "marble", "side": "marble"}, hardness=3, tool="pickaxe",
                color=(220, 220, 220), furniture="water_source", tags=["water", "civic", "beauty"])
STATUE = cube("statue", "Statue", tex={"top": "statue_top", "bottom": "marble", "side": "statue_side", "front": "statue_front"},
              hardness=4, tool="pickaxe", color=(200, 200, 196), furniture="art", tags=["beauty", "civic", "history"])
GRAVESTONE = _add("gravestone", "Gravestone", shape="gravestone", **{"pass": "opaque"}, tex="gravestone", hardness=3,
                  tool="pickaxe", color=(120, 120, 124), furniture="grave", tags=["grave", "text"])
TARGET_DUMMY = cube("target_dummy", "Training Dummy", tex={"top": "hay_top", "bottom": "hay_top", "side": "dummy_side"}, hardness=1,
                    mat="plant", color=(190, 160, 80), furniture="training", tags=["training"])
ANIMAL_TROUGH = cube("trough", "Feed Trough", tex={"top": "trough_top", "bottom": "planks:pine", "side": "planks:pine"},
                     hardness=1.5, tool="axe", mat="wood", color=(140, 110, 60), furniture="trough", tags=["farm"])
WINDMILL_SAIL = cube("windmill_sail", "Windmill Sail", tex="sail", hardness=1, mat="cloth", opaque=False, **{"pass": "cutout"},
                     color=(230, 220, 200), tags=["mechanical", "mill"])
WATERWHEEL = cube("waterwheel", "Waterwheel Paddle", tex="planks:pine", hardness=2, tool="axe", mat="wood",
                  color=(110, 80, 50), tags=["mechanical", "mill", "water"])
CHIMNEY_TOP = cube("chimney_top", "Chimney Pot", tex={"top": "chimney_top", "bottom": "bricks", "side": "bricks"}, hardness=2,
                   tool="pickaxe", color=(150, 80, 66), tags=["build"])
BANNER = _add("banner", "Banner", shape="banner", solid=False, **{"pass": "cutout"}, tex="banner", hardness=0.5, mat="cloth",
              color=(160, 40, 40), tags=["decor", "civic"])
BOOK_PILE = _add("book_pile", "Stack of Books", shape="potted", **{"pass": "cutout"}, tex="books_pile", hardness=0.3,
                 mat="cloth", color=(120, 60, 50), drops="book", furniture="decor", tags=["knowledge", "decor"])

# --------------------------------------------------------------------------
# Profession stations. A building with a door and one of these blocks is a
# workplace/store of that profession. Each station is owned by exactly one NPC
# (tile entity 'owner') and has a tier (1..3) that unlocks better recipes.
STATION_DEFS = [
    # key, label, profession, store type, color, motif
    ("butcher_block", "Butcher Block", "butcher", "Butchery", (150, 60, 50), "cleaver"),
    ("bakery_oven", "Bakery Oven", "baker", "Bakery", (170, 100, 60), "bread"),
    ("smithing_anvil", "Smithing Anvil", "blacksmith", "Smithy", (70, 70, 76), "anvil"),
    ("carpentry_bench", "Carpentry Bench", "carpenter", "Carpentry", (150, 110, 60), "saw"),
    ("loom", "Loom", "weaver", "Weavery", (170, 140, 100), "threads"),
    ("sewing_table", "Sewing Table", "tailor", "Clothier", (160, 90, 120), "needle"),
    ("tanning_rack", "Tanning Rack", "tanner", "Tannery", (130, 90, 50), "hide"),
    ("pottery_wheel", "Pottery Wheel", "potter", "Pottery", (180, 110, 70), "pot"),
    ("kiln", "Kiln", "potter", "Kilnworks", (150, 90, 70), "flame"),
    ("glass_furnace", "Glassblower's Furnace", "glassblower", "Glassworks", (90, 140, 160), "bottle"),
    ("brewing_vat", "Brewing Vat", "brewer", "Brewery", (120, 80, 40), "mug"),
    ("alchemy_table", "Alchemy Table", "alchemist", "Apothecary", (90, 60, 120), "flask"),
    ("jeweler_bench", "Jeweler's Bench", "jeweler", "Jeweler", (200, 170, 80), "gem"),
    ("printing_press", "Printing Press", "printer", "Print Shop", (80, 80, 90), "page"),
    ("scribe_desk", "Scribe's Desk", "scribe", "Scriptorium", (120, 90, 60), "quill"),
    ("cheese_press", "Cheese Press", "cheesemaker", "Creamery", (220, 200, 120), "cheese"),
    ("soap_cauldron", "Soap Cauldron", "chandler", "Chandlery", (110, 110, 120), "bubbles"),
    ("apiary_frame", "Apiary Frame", "beekeeper", "Apiary", (220, 170, 60), "bee"),
    ("dye_vat", "Dye Vat", "dyer", "Dyeworks", (120, 60, 160), "drops"),
    ("millstone", "Millstone", "miller", "Mill", (150, 150, 150), "wheat"),
    ("stonecutter", "Stonecutter", "mason", "Masonry", (130, 130, 130), "brick"),
    ("gunsmith_bench", "Gunsmith Bench", "gunsmith", "Gunsmith", (60, 60, 60), "gun"),
    ("tinker_bench", "Tinker's Bench", "tinkerer", "Machine Shop", (150, 120, 70), "gear"),
    ("fishmonger_table", "Fishmonger Table", "fishmonger", "Fish Market", (90, 140, 170), "fish"),
    ("grocer_stall", "Grocer's Stall", "grocer", "Greengrocer", (110, 160, 70), "apple"),
    ("tavern_bar", "Tavern Bar", "barkeep", "Tavern", (110, 70, 40), "mug"),
    ("cooking_range", "Cooking Range", "cook", "Eatery", (80, 80, 84), "pan"),
    ("pawn_counter", "Pawn Counter", "pawnbroker", "Pawnshop", (100, 90, 60), "coin"),
    ("teller_counter", "Teller Counter", "banker", "Bank", (60, 90, 70), "coin"),
    ("exchange_terminal", "Exchange Terminal", "stockbroker", "Exchange", (40, 80, 60), "chart"),
    ("medical_station", "Medical Station", "doctor", "Clinic", (230, 230, 230), "cross"),
    ("holy_altar", "Sanctum Altar", "priest", "Temple", (230, 210, 160), "sun"),
    ("library_desk", "Librarian's Desk", "librarian", "Library", (120, 80, 50), "book"),
    ("general_counter", "General Counter", "merchant", "General Store", (140, 110, 70), "sack"),
    ("clothing_rack", "Clothing Rack", "clothier", "Boutique", (180, 120, 160), "shirt"),
    ("barber_chair", "Barber Chair", "barber", "Barbershop", (180, 60, 60), "scissors"),
    ("trainer_post", "Trainer's Post", "animal_trainer", "Stables", (130, 100, 60), "horseshoe"),
    ("armor_stand", "Armorer's Stand", "armorer", "Armory", (110, 110, 120), "shield"),
    ("fletcher_table", "Fletcher Table", "fletcher", "Bowyer", (150, 120, 70), "arrow"),
    ("farm_station", "Seed Bench", "farmer", "Seed Store", (120, 150, 70), "sprout"),
    ("chopping_block", "Chopping Block", "lumberjack", "Lumber Yard", (140, 100, 60), "axe"),
    ("mine_cart", "Ore Cart", "miner", "Mining Office", (90, 90, 96), "pick"),
    ("guard_post", "Guard Post", "guard", "Guardhouse", (100, 100, 110), "sword"),
    ("noble_desk", "Noble's Writing Desk", "noble", "Manor Office", (120, 40, 60), "crown"),
    ("music_stand", "Music Stand", "musician", "Music Hall", (110, 80, 60), "note"),
    ("school_desk", "Teacher's Desk", "teacher", "School", (130, 100, 70), "abc"),
    ("florist_bench", "Florist Bench", "florist", "Florist", (200, 110, 160), "flower"),
    ("ceo_desk", "Executive Desk", "executive", "Bank HQ", (40, 40, 50), "chart"),
    ("builder_table", "Builder's Table", "builder", "Builders' Guild", (160, 130, 90), "hammer"),
    ("fishing_dock", "Fishing Rack", "fisher", "Fishery", (120, 110, 90), "fish"),
    ("hunter_rack", "Hunter's Rack", "hunter", "Hunting Lodge", (110, 90, 60), "bow"),
    ("shepherd_post", "Shearing Post", "shepherd", "Wool Farm", (220, 220, 210), "wool"),
    ("realtor_desk", "Land Registry", "clerk", "Town Hall", (150, 120, 90), "scroll"),
]
STATIONS = {}
PROFESSION_TO_STATION = {}
for _k, _label, _prof, _store, _col, _motif in STATION_DEFS:
    STATIONS[_k] = _add(_k, _label, shape="station", **{"pass": "opaque"},
                        tex={"top": "st_top:" + _k, "bottom": "planks:dark", "side": "st_side:" + _k, "front": "st_front:" + _k},
                        hardness=3, tool="axe", mat="wood", color=_col, station={"profession": _prof, "store": _store, "motif": _motif},
                        container=27, tags=["station", "work"])
    PROFESSION_TO_STATION.setdefault(_prof, _k)

# (new blocks only ever go on the end: chunks on disk store ids)
# A waypoint: a glowing marker stone.  The one the player last set down is where they respawn; its marker shows
# through the world (O), and L takes them back to it.
WAYPOINT = _add("waypoint", "Waypoint", tex={"top": "waypoint_top", "side": "waypoint_side", "bottom": "waypoint_bottom"}, hardness=1.2,
                mat="stone", light=10, color=(90, 150, 230), tags=["waypoint", "light"], value=8)

# --------------------------------------------------------------------------
# Generation version 2 (worlds, flora, cultures, NPC builders and explorers).  Appended: ids above never move.
# -- trees: new woods and foliage (registered in LOG / LEAVES so everything that knows trees knows these)
for _w, _col in [("redwood", (140, 70, 50)), ("cherry", (120, 70, 66)), ("palm", (150, 120, 80)), ("maple", (130, 96, 70))]:
    WOOD_COLORS[_w] = _col
    LOG[_w] = _add("log_" + _w, _w.capitalize() + (" Trunk" if _w == "palm" else " Log"),
                   tex={"top": "log_top:" + _w, "bottom": "log_top:" + _w, "side": "log_side:" + _w}, hardness=2.0, tool="axe",
                   mat="wood", color=_col, flammable=True, tags=["wood", "log", "natural"])
for _w, _col, _tint in [("maple", (178, 52, 34), None), ("golden", (222, 170, 46), None), ("spruce", (40, 78, 58), "foliage"),
                        ("willow", (96, 140, 60), "foliage"), ("redwood", (44, 86, 44), "foliage"), ("palm", (70, 130, 50), "foliage")]:
    LEAVES[_w] = _add("leaves_" + _w, _w.capitalize() + (" Needles" if _w in ("spruce", "redwood") else (" Fronds" if _w == "palm" else " Leaves")),
                      shape="cube", solid=True, opaque=False, **{"pass": "cutout"}, tex="leaves:" + _w, hardness=0.2, tool="shears",
                      mat="leaves", tint=_tint, color=_col, flammable=True, drops="leaf_litter", tags=["leaves", "natural", "foliage"])
PLANKS["cherry"] = cube("planks_cherry", "Cherry Planks", tex="planks:cherry", hardness=2.0, tool="axe", mat="wood", color=(176, 100, 90),
                        flammable=True, tags=["wood", "build", "luxury"])
PLANKS["redwood"] = cube("planks_redwood", "Redwood Planks", tex="planks:redwood", hardness=2.0, tool="axe", mat="wood", color=(150, 76, 52),
                         flammable=True, tags=["wood", "build"])
# -- ground cover
GRASS_TIP = _add("grass_tip", "Tall Grass", shape="cross", solid=False, **{"pass": "cutout"}, tex="grass_tip", hardness=0, mat="plant",
                 tint="grass", color=(96, 150, 64), replaceable=True, drops=None, tags=["plant", "foliage", "cover", "upper"])
LEAF_LITTER = _add("leaf_litter", "Leaf Litter", shape="carpet", tex="leaf_litter", hardness=0.05, mat="plant", color=(150, 90, 40),
                   replaceable=True, flammable=True, tags=["natural", "plant", "litter"])
MOSS_CARPET = _add("moss_carpet", "Moss Carpet", shape="carpet", tex="moss_carpet", hardness=0.05, mat="plant", color=(84, 116, 52),
                   replaceable=True, tags=["natural", "plant", "litter"])
PEBBLES = _add("pebbles", "Pebbles", shape="carpet", tex="pebbles", hardness=0.1, tool="shovel", mat="gravel", color=(136, 132, 126),
               replaceable=True, drops="pebble", tags=["natural", "stone", "litter"])
CATTAIL = _add("cattail", "Cattails", shape="cross", solid=False, **{"pass": "cutout"}, tex="cattail", hardness=0, mat="plant",
               color=(110, 120, 60), replaceable=True, drops="reed", tags=["plant", "cover", "water_plant"])
GLOW_LICHEN = _add("glow_lichen", "Glow Lichen", shape="vine", solid=False, **{"pass": "cutout"}, tex="glow_lichen", hardness=0.1,
                   mat="plant", light=7, color=(150, 200, 150), replaceable=True, drops=None, tags=["plant", "cave"])
BAMBOO = _add("bamboo", "Bamboo", shape="pole", **{"pass": "cutout"}, tex={"all": "bamboo", "top": "bamboo_top"}, hardness=0.8,
              tool="axe", mat="plant", color=(110, 160, 60), flammable=True, tags=["plant", "natural", "bamboo"])
TERRA = {}
for _c, _col in [("orange", (170, 96, 46)), ("yellow", (186, 136, 56)), ("cream", (210, 180, 150)), ("brown", (96, 66, 50)),
                 ("red", (150, 68, 52))]:
    TERRA[_c] = cube("terracotta_" + _c, _c.capitalize() + " Terracotta", tex="terracotta:" + "#%02x%02x%02x" % _col, hardness=1.25,
                     tool="pickaxe", color=_col, tags=["natural", "build", "terracotta"])
# -- the lost civilisation (precursor ruins, vaults, temples): weathered grey stone, gold inlay, blue rune light
ANCIENT_BRICKS = cube("ancient_bricks", "Ancient Bricks", hardness=4, tool="pickaxe", color=(134, 138, 140), tags=["stone", "build", "ancient"])
ANCIENT_MOSSY = cube("ancient_bricks_mossy", "Mossy Ancient Bricks", hardness=4, tool="pickaxe", color=(110, 128, 104),
                     tags=["stone", "build", "ancient", "old"])
ANCIENT_CRACKED = cube("ancient_bricks_cracked", "Cracked Ancient Bricks", hardness=3.5, tool="pickaxe", color=(120, 122, 124),
                       tags=["stone", "build", "ancient", "old"])
ANCIENT_TILES = cube("ancient_tiles", "Ancient Floor Tiles", hardness=4, tool="pickaxe", color=(170, 168, 160), tags=["floor", "ancient"])
ANCIENT_GLYPHS = cube("ancient_glyphs", "Carved Glyph Stone", hardness=4, tool="pickaxe", color=(150, 146, 130),
                      tags=["stone", "build", "ancient", "history"], value=6)
ANCIENT_PILLAR = cube("ancient_pillar", "Ancient Pillar", tex={"top": "ancient_pillar_top", "bottom": "ancient_pillar_top",
                                                              "side": "ancient_pillar"}, hardness=4, tool="pickaxe",
                      color=(176, 172, 160), tags=["stone", "build", "ancient"])
ANCIENT_TRIM = cube("ancient_trim", "Gilded Trim Stone", hardness=4, tool="pickaxe", color=(190, 160, 90),
                    tags=["stone", "build", "ancient", "luxury"], value=12)
RUNE_LAMP = cube("rune_lamp", "Rune Lamp", hardness=3, tool="pickaxe", light=13, color=(170, 220, 240), tags=["ancient", "light"], value=20)
ANCIENT_CORE = cube("ancient_core", "Ancient Core", hardness=30, tool="pickaxe", light=15, color=(190, 235, 255),
                    tags=["ancient", "light", "relic", "luxury"], value=400)
JADE = cube("jade_block", "Jade", hardness=3, tool="pickaxe", color=(70, 150, 110), tags=["stone", "build", "luxury", "ancient"], value=14)
# -- NeoTokyo and the 2026 city
PAPER_SCREEN = cube("paper_screen", "Paper Screen", hardness=0.4, tool="axe", mat="cloth", opaque=False, **{"pass": "cutout"},
                    color=(236, 228, 206), flammable=True, tags=["build", "neo", "screen"])
TATAMI = cube("tatami", "Tatami", hardness=0.6, mat="plant", color=(186, 180, 110), flammable=True, tags=["floor", "neo"])
LACQUER = cube("lacquer_red", "Lacquered Wood", hardness=2.0, tool="axe", mat="wood", color=(178, 40, 34), flammable=True,
               tags=["wood", "build", "neo", "holy"])
ROOF["kawara"] = cube("roof_kawara", "Kawara Roof Tiles", tex="roof:kawara", hardness=1.5, tool="pickaxe", color=(58, 64, 80),
                      tags=["roof", "build", "neo"])
STAIRS["kawara"] = _add("stairs_kawara", "Kawara Stairs", shape="stairs", **{"pass": "opaque"}, tex="roof:kawara", hardness=1.5,
                        tool="pickaxe", mat="stone", color=(58, 64, 80), tags=["build", "stairs"])
for _c, _col in [("red", (255, 60, 60)), ("blue", (70, 110, 255)), ("purple", (190, 80, 255))]:
    NEON[_c] = cube("neon_" + _c, _c.capitalize() + " Neon", tex="neon:" + "#%02x%02x%02x" % _col, hardness=0.5, mat="glass",
                    light=11, color=_col, tags=["decor", "modern", "light"])
GLASS_TEAL = cube("glass_teal", "Curtain Glass", hardness=0.3, mat="glass", opaque=False, **{"pass": "blend"}, color=(80, 150, 160),
                  drops=None, tags=["build", "glass", "modern"])
STEEL_WINDOW = cube("steel_window", "Steel-Framed Window", hardness=0.5, mat="glass", opaque=False, **{"pass": "cutout"},
                    color=(170, 196, 210), drops=None, tags=["build", "glass", "modern"])
FACADE_PANEL = cube("facade_panel", "Facade Panel", hardness=1.8, tool="pickaxe", color=(200, 202, 204), tags=["build", "modern"])
ZEBRA = cube("asphalt_zebra", "Crosswalk", tex="zebra", hardness=1.5, tool="pickaxe", color=(120, 120, 122), tags=["road", "modern"])
LED_PANEL = cube("led_panel", "LED Panel", hardness=0.5, mat="glass", light=15, color=(240, 244, 250), tags=["light", "modern"])
PLANTER = cube("planter", "Planter", tex={"top": "planter_top", "bottom": "concrete:gray", "side": "planter_side"}, hardness=1.5,
               tool="pickaxe", color=(120, 120, 116), furniture="decor", tags=["decor", "modern", "beauty"])
TRAFFIC_LIGHT = _add("traffic_light", "Traffic Light", shape="signal", **{"pass": "cutout"},
                     tex={"all": "lamp_post", "top": "signal_box", "front": "signal_face"}, hardness=2, tool="pickaxe", mat="metal",
                     light=6, color=(40, 40, 44), tags=["road", "modern", "light"])
HANGING_LANTERN = _add("hanging_lantern", "Hanging Lantern", shape="hanging", solid=False, **{"pass": "cutout"},
                       tex={"all": "hanging_lantern", "top": "chain"}, hardness=0.5, mat="metal", light=14, color=(240, 190, 100),
                       tags=["light", "decor", "cozy"])
PAPER_LANTERN = _add("paper_lantern", "Paper Lantern", shape="hanging", solid=False, **{"pass": "cutout"},
                     tex={"all": "paper_lantern", "top": "chain"}, hardness=0.3, mat="cloth", light=13, color=(220, 60, 40),
                     flammable=True, tags=["light", "decor", "neo"])
# -- the café
COFFEE_CUP = _add("coffee_cup", "Coffee Cup", shape="cup", solid=False, **{"pass": "cutout"}, tex="coffee_cup", hardness=0.1,
                  mat="glass", color=(236, 230, 220), tags=["decor", "cafe"])
MENU_BOARD = _add("menu_board", "Menu Board", shape="sign", solid=False, **{"pass": "cutout"}, tex="menu_board", hardness=1, tool="axe",
                  mat="wood", color=(40, 44, 40), tags=["decor", "text", "cafe"])
BAR_STOOL = _add("bar_stool", "Bar Stool", shape="stool", **{"pass": "opaque"}, tex={"all": "bar_stool", "top": "bar_stool_top"},
                 hardness=1, tool="pickaxe", mat="metal", color=(60, 50, 44), furniture="seat", tags=["furniture", "seat", "modern", "cafe"])
CAFE_TABLE = _add("cafe_table", "Café Table", shape="table", **{"pass": "opaque"}, tex={"all": "planks:dark", "top": "cafe_table_top"},
                  hardness=2, tool="axe", mat="wood", color=(86, 60, 40), furniture="table", tags=["furniture", "cafe"])
# -- builders and travellers
SCAFFOLD = _add("scaffolding", "Scaffolding", shape="scaffold", solid=False, **{"pass": "cutout"}, tex={"all": "scaffold", "top": "scaffold_top"},
                hardness=0.3, tool="axe", mat="wood", color=(190, 160, 100), climb=True, flammable=True, tags=["build", "scaffold"])
CAMPFIRE = _add("campfire", "Campfire", shape="campfire", **{"pass": "cutout"}, tex={"all": "campfire_log", "top": "campfire_fire"},
                hardness=1, tool="axe", mat="wood", light=14, color=(230, 120, 40), damage=1, furniture="fireplace",
                tags=["light", "warmth", "camp"])
BEDROLL = _add("bedroll", "Bedroll", shape="bed", **{"pass": "opaque"}, tex={"all": "bed:bedroll"}, hardness=0.3, mat="cloth",
               color=(96, 110, 70), furniture="bed", tags=["furniture", "bed", "camp", "poor"])
CAIRN = _add("cairn", "Trail Cairn", shape="potted", **{"pass": "cutout"}, tex="cairn", hardness=0.6, tool="pickaxe", color=(140, 136, 128),
             tags=["camp", "trail", "decor"])

# -- profession stations of generation 2 (appended to STATION_DEFS once created, so everything that lists stations sees them)
STATION_DEFS_V2 = [
    ("espresso_machine", "Espresso Machine", "barista", "Coffee Shop", (96, 64, 52), "cup"),
    ("cartographer_table", "Cartographer's Table", "explorer", "Explorers' Lodge", (150, 128, 88), "compass"),
    ("noodle_counter", "Noodle Counter", "noodle_chef", "Noodle Bar", (176, 64, 44), "bowl"),
    ("arcade_cabinet", "Arcade Cabinet", "arcade_keeper", "Arcade", (70, 46, 130), "joystick"),
    ("curator_desk", "Curator's Desk", "curator", "Museum", (116, 94, 72), "relic"),
    ("konbini_counter", "Convenience Counter", "cashier", "Convenience Store", (60, 140, 120), "sack"),
]
for _k, _label, _prof, _store, _col, _motif in STATION_DEFS_V2:
    STATIONS[_k] = _add(_k, _label, shape="station", **{"pass": "opaque"},
                        tex={"top": "st_top:" + _k, "bottom": "planks:dark", "side": "st_side:" + _k, "front": "st_front:" + _k},
                        hardness=3, tool="axe", mat="wood", color=_col, station={"profession": _prof, "store": _store, "motif": _motif},
                        container=27, tags=["station", "work"])
    PROFESSION_TO_STATION.setdefault(_prof, _k)
STATION_DEFS = STATION_DEFS + STATION_DEFS_V2

# The NPC Display Stand: a shallow alien plate that holds a person in a floating stasis field (sim/display.py).
# Appended: ids above never move.  Never generated in any world.
DISPLAY_STAND = _add("display_stand", "NPC Display Stand", shape="plate", **{"pass": "opaque"},
                     tex={"top": "display_top", "side": "display_side", "bottom": "display_side", "front": "display_emit"},
                     hardness=3.0, tool="pickaxe", mat="metal", light=6, color=(60, 200, 230),
                     tags=["alien", "device", "display", "metal"], value=20)

# The Breeder: a large placeable machine that makes babies (sim/breeder.py) - a male NPC sealed in a canister, a female
# held in a frame on the outside right.  A player-only device, nothing to do with the Hollow.  The plate is its footprint;
# web/js/breeder.js draws the machine (the glass canister, the frame) on top.  Appended: ids above never move.
BREEDER = _add("breeder", "Breeder", shape="plate", **{"pass": "opaque"},
               tex={"top": "breeder_top", "side": "breeder_side", "bottom": "breeder_side", "front": "breeder_emit"},
               hardness=3.0, tool="pickaxe", mat="metal", light=6, color=(255, 93, 143),
               tags=["device", "breeder", "metal", "machine"], value=40)

# --------------------------------------------------------------------------
# Generation 3 (the world revamp): the materials and furnishings of the new cultural architecture
# (sentient/build/structures).  Only existing shapes, so the browser and the server collide alike without new code.
# Appended: ids above never move.
G3_BLOCKS = []


def _g3(bid):
    G3_BLOCKS.append(bid)
    return bid


# -- walls, floors and cladding
WHITE_COMPOSITE = _g3(cube("white_composite", "White Composite", hardness=2.2, tool="pickaxe", color=(234, 236, 238),
                           tags=["build", "modern", "future"]))
HEX_GLASS = _g3(cube("hex_glass", "Honeycomb Glass", hardness=0.4, mat="glass", opaque=False, **{"pass": "blend"},
                     color=(110, 180, 205), drops=None, tags=["build", "glass", "modern", "future"]))
BRICKS_WHITE = _g3(cube("bricks_white", "White Bricks", hardness=2.0, tool="pickaxe", color=(222, 216, 204), tags=["build", "mid"]))
BRICKS_BROWN = _g3(cube("bricks_brown", "Brown Bricks", hardness=2.0, tool="pickaxe", color=(118, 78, 58), tags=["build", "mid"]))
LIMESTONE_BRICKS = _g3(cube("limestone_bricks", "Limestone Ashlar", hardness=1.6, tool="pickaxe", color=(212, 202, 172),
                            tags=["stone", "build", "mid"]))
BASALT_BRICKS = _g3(cube("basalt_bricks", "Basalt Bricks", hardness=2.4, tool="pickaxe", color=(66, 66, 72), tags=["stone", "build"]))
LATTICE_WINDOW = _g3(cube("lattice_window", "Lattice Window", hardness=0.6, tool="axe", mat="wood", opaque=False, **{"pass": "cutout"},
                          color=(160, 52, 40), flammable=True, tags=["build", "neo", "screen"]))
WOOD_PANEL = _g3(cube("wood_panel", "Carved Wood Panelling", hardness=2.0, tool="axe", mat="wood", color=(110, 72, 44), flammable=True,
                      tags=["wood", "build"]))
MOSAIC_TILES = _g3(cube("mosaic_tiles", "Mosaic Tiles", hardness=1.5, tool="pickaxe", color=(196, 150, 104), tags=["floor", "luxury"]))
GREEN_TILES = _g3(cube("green_tiles", "Green Glazed Tiles", hardness=1.5, tool="pickaxe", color=(128, 174, 148), tags=["floor", "mid"]))
METAL_CLADDING = _g3(cube("metal_cladding", "Metal Cladding", hardness=3.5, tool="pickaxe", mat="metal", color=(148, 154, 160),
                          tags=["metal", "build", "modern", "industrial"]))
STEEL_FRAME = _g3(cube("steel_frame", "Steel Truss", hardness=4, tool="pickaxe", mat="metal", opaque=False, **{"pass": "cutout"},
                       color=(84, 90, 98), tags=["metal", "build", "modern", "industrial"]))
BRICK_PAVERS = _g3(cube("brick_pavers", "Brick Pavers", hardness=1.8, tool="pickaxe", color=(156, 92, 70), tags=["road", "build"]))
ROOF["copper"] = _g3(cube("roof_copper", "Verdigris Roofing", tex="roof:copper", hardness=1.5, tool="pickaxe", mat="metal",
                          color=(86, 160, 132), tags=["roof", "build"]))
# -- shaped pieces
SOLAR_PANEL = _g3(_add("solar_panel", "Solar Panel", shape="slab", **{"pass": "opaque"},
                       tex={"top": "solar_panel", "bottom": "metal_plate", "side": "solar_side"}, hardness=1.5, tool="pickaxe",
                       mat="metal", color=(38, 58, 104), tags=["build", "modern", "future", "energy"]))
GLASS_RAILING = _g3(_add("glass_railing", "Glass Railing", shape="pane", **{"pass": "cutout"}, tex="glass_railing", hardness=0.8,
                         tool="pickaxe", mat="glass", color=(190, 220, 230), tags=["fence", "glass", "modern"]))
STAIRS["composite"] = _g3(_add("stairs_composite", "Composite Stairs", shape="stairs", **{"pass": "opaque"}, tex="white_composite",
                               hardness=2.0, tool="pickaxe", mat="stone", color=(234, 236, 238), tags=["build", "stairs"]))
SLAB["composite"] = _g3(_add("slab_composite", "Composite Slab", shape="slab", **{"pass": "opaque"}, tex="white_composite",
                             hardness=2.0, tool="pickaxe", mat="stone", color=(234, 236, 238), tags=["build", "slab"]))
STAIRS["limestone"] = _g3(_add("stairs_limestone", "Limestone Stairs", shape="stairs", **{"pass": "opaque"}, tex="limestone_bricks",
                               hardness=1.6, tool="pickaxe", mat="stone", color=(212, 202, 172), tags=["build", "stairs"]))
SLAB["limestone"] = _g3(_add("slab_limestone", "Limestone Slab", shape="slab", **{"pass": "opaque"}, tex="limestone_bricks",
                             hardness=1.6, tool="pickaxe", mat="stone", color=(212, 202, 172), tags=["build", "slab"]))
STAIRS["basalt"] = _g3(_add("stairs_basalt", "Basalt Stairs", shape="stairs", **{"pass": "opaque"}, tex="basalt_bricks",
                            hardness=2.4, tool="pickaxe", mat="stone", color=(66, 66, 72), tags=["build", "stairs"]))
STAIRS["copper"] = _g3(_add("stairs_copper", "Verdigris Roof Stairs", shape="stairs", **{"pass": "opaque"}, tex="roof:copper",
                            hardness=1.5, tool="pickaxe", mat="metal", color=(86, 160, 132), tags=["build", "stairs"]))
# -- furnishings and decor
# (rugs are kept out of CARPET: generation 2's palettes choose among CARPET's values, and must keep choosing as before)
RUG = {}
for _c, _col in [("persian", (150, 48, 40)), ("azure", (50, 80, 140)), ("jade", (60, 120, 90))]:
    RUG[_c] = _g3(_add("rug_" + _c, _c.capitalize() + " Rug", shape="carpet", tex="rug:" + _c, hardness=0.1, mat="cloth",
                                   color=_col, flammable=True, tags=["decor", "cloth", "furniture", "rug"]))
CHANDELIER = _g3(_add("chandelier", "Chandelier", shape="hanging", solid=False, **{"pass": "cutout"},
                      tex={"all": "chandelier", "top": "chain"}, hardness=0.5, mat="metal", light=15, color=(240, 206, 120),
                      tags=["light", "decor", "luxury"]))
DISPLAY_CASE = _g3(cube("display_case", "Display Case", tex={"top": "display_case_top", "bottom": "planks:dark", "side": "display_case_side"},
                        hardness=1.0, mat="glass", color=(180, 200, 206), tags=["furniture", "shop", "decor"]))
GOODS_SHELF = _g3(cube("goods_shelf", "Goods Shelf", tex={"top": "planks:dark", "bottom": "planks:dark", "side": "goods_shelf"},
                       hardness=1.5, tool="axe", mat="wood", color=(130, 96, 60), flammable=True, tags=["furniture", "shop", "decor"]))
BREAD_CRATE = _g3(cube("bread_crate", "Bread Crate", tex={"top": "bread_crate_top", "bottom": "crate", "side": "crate"}, hardness=1.0,
                       tool="axe", mat="wood", color=(190, 140, 80), flammable=True, tags=["furniture", "shop", "food", "decor"]))
PRODUCE_CRATE = _g3(cube("produce_crate", "Produce Crate", tex={"top": "produce_crate_top", "bottom": "crate", "side": "crate"},
                         hardness=1.0, tool="axe", mat="wood", color=(150, 150, 70), flammable=True, tags=["furniture", "shop", "food", "decor"]))
FRIDGE = _g3(cube("fridge", "Refrigerator", tex={"top": "fridge_side", "bottom": "fridge_side", "side": "fridge_side", "front": "fridge_front"},
                  hardness=2.5, tool="pickaxe", mat="metal", color=(226, 228, 230), container=18, furniture="storage",
                  tags=["furniture", "storage", "modern", "cook"]))
BIG_SCREEN = _g3(cube("big_screen", "Screen Wall", tex={"top": "screen_back", "bottom": "screen_back", "side": "screen_back", "front": "big_screen"},
                      hardness=1.0, mat="glass", light=10, color=(50, 90, 150), furniture="decor", tags=["decor", "modern", "screen"]))
SERVER_RACK = _g3(cube("server_rack", "Server Rack", tex={"top": "metal_plate", "bottom": "metal_plate", "side": "server_rack"},
                       hardness=3.0, tool="pickaxe", mat="metal", light=4, color=(40, 44, 50), tags=["modern", "tech", "decor"]))
LAB_BENCH = _g3(cube("lab_bench", "Lab Bench", tex={"top": "lab_top", "bottom": "counter_side", "side": "lab_side"}, hardness=2.0,
                     tool="pickaxe", mat="metal", color=(210, 214, 216), tags=["furniture", "modern", "work"]))
WATER_TANK = _g3(cube("water_tank", "Water Tank", tex={"top": "tank_top", "bottom": "tank_top", "side": "tank_side"}, hardness=2.0,
                      tool="axe", mat="wood", color=(120, 84, 56), flammable=True, tags=["industrial", "decor"]))
MONORAIL_TRACK = _g3(cube("monorail_track", "Monorail Track", tex={"top": "rail_top", "bottom": "concrete:gray", "side": "rail_side"},
                          hardness=3.0, tool="pickaxe", color=(150, 152, 156), tags=["road", "modern", "future"]))
CLOCK_FACE = _g3(cube("clock_face", "Clock Face", tex={"top": "limestone_bricks", "bottom": "limestone_bricks", "side": "clock_face"},
                      hardness=2.0, tool="pickaxe", color=(230, 224, 200), tags=["decor", "civic"]))
BELL = _g3(_add("bell", "Bell", shape="hanging", solid=False, **{"pass": "cutout"}, tex={"all": "bell", "top": "chain"}, hardness=1.0,
                tool="pickaxe", mat="metal", color=(200, 160, 70), tags=["decor", "civic", "holy"]))
FLOWER_BOX = _g3(cube("flower_box", "Flower Box", tex={"top": "flower_box_top", "bottom": "planks:dark", "side": "flower_box_side"},
                      hardness=0.8, tool="axe", mat="wood", color=(150, 110, 70), furniture="decor", flammable=True,
                      tags=["decor", "beauty"]))
AWNING = {}
for _c, _col in [("red", (176, 44, 40)), ("green", (52, 120, 70)), ("blue", (46, 74, 150)), ("yellow", (220, 176, 52))]:
    AWNING[_c] = _g3(cube("awning_" + _c, _c.capitalize() + " Striped Awning", tex="awning:" + "#%02x%02x%02x" % _col, hardness=0.6,
                          mat="cloth", color=_col, flammable=True, tags=["cloth", "decor", "awning"]))
BANNERS = {}
for _c, _col in [("blue", (46, 70, 150)), ("green", (52, 112, 64)), ("gold", (200, 160, 52)), ("black", (34, 34, 40))]:
    BANNERS[_c] = _g3(_add("banner_" + _c, _c.capitalize() + " Banner", shape="banner", solid=False, **{"pass": "cutout"},
                          tex="banner:" + "#%02x%02x%02x" % _col, hardness=0.5, mat="cloth", color=_col, flammable=True,
                          tags=["decor", "civic"]))

# --------------------------------------------------------------------------
# The Hollow (sentient/hollow, docs/hollow.md): an alien hive's materials, machines and the devices it keeps its captives
# in.  Appended: ids above never move.  Only existing shapes, so the server and the browser collide alike; the living
# parts of the devices (glands, lids, cocoons, crowns, the wheel, the organ's pipes) are drawn from their tiles by
# web/js/hollow/devices.js.  A furniture value outside towns.FURN_ANCHOR changes nothing in a town; it only makes the
# block face whoever places it (Session.place_block).
HOLLOW_BLOCKS = []


def _hv(bid_):
    HOLLOW_BLOCKS.append(bid_)
    return bid_


HOLLOW_CARAPACE = _hv(cube("hollow_carapace", "Hollow Carapace", tex={"top": "hollow_carapace_top", "bottom": "hollow_carapace_top",
                                                                    "side": "hollow_carapace"},
                           hardness=6, tool="pickaxe", mat="metal", color=(24, 30, 27), tags=["hollow", "alien", "build"]))
HOLLOW_BONE = _hv(cube("hollow_bone", "Hollow Bone", tex={"top": "hollow_bone_top", "bottom": "hollow_bone_top", "side": "hollow_bone"},
                       hardness=4, tool="pickaxe", color=(200, 192, 170), tags=["hollow", "alien", "build"]))
HOLLOW_FLESH = _hv(cube("hollow_flesh", "Hollow Flesh-Wall", hardness=2.5, tool="axe", mat="plant", color=(84, 34, 46),
                        tags=["hollow", "alien", "build", "organic"]))
HOLLOW_RESIN = _hv(cube("hollow_resin", "Hollow Resin", hardness=1.5, tool="pickaxe", mat="glass", opaque=False, **{"pass": "blend"},
                        light=3, color=(196, 132, 44), tags=["hollow", "alien", "glass", "organic"]))
HOLLOW_DECK = _hv(cube("hollow_deck", "Hollow Deck", hardness=5, tool="pickaxe", mat="metal", color=(32, 38, 35),
                       tags=["hollow", "alien", "floor"]))
HOLLOW_GRATE = _hv(cube("hollow_grate", "Hollow Grate", hardness=4, tool="pickaxe", mat="metal", opaque=False, **{"pass": "cutout"},
                        color=(44, 52, 47), tags=["hollow", "alien", "floor"]))
HOLLOW_GLASS = _hv(cube("hollow_glass", "Hollow Glass", hardness=0.8, tool="pickaxe", mat="glass", opaque=False, **{"pass": "blend"},
                        color=(46, 96, 66), tags=["hollow", "alien", "glass"]))
HOLLOW_LAMP = _hv(cube("hollow_lamp", "Lumen Node", hardness=2, tool="pickaxe", mat="glass", light=12, color=(93, 255, 138),
                       tags=["hollow", "alien", "light"]))
HOLLOW_VEIN = _hv(_add("hollow_vein", "Lumen Vein", shape="vine", solid=False, **{"pass": "cutout"}, hardness=0.5, mat="plant", light=10,
                       color=(93, 255, 138), tags=["hollow", "alien", "light", "decor"]))
HOLLOW_CONDUIT = _hv(_add("hollow_conduit", "Lumen Conduit", shape="pipe", **{"pass": "cutout"}, hardness=4, tool="pickaxe", mat="metal",
                          light=6, color=(60, 200, 110), tags=["hollow", "alien", "industrial"]))
HOLLOW_BARS = _hv(_add("hollow_bars", "Hollow Bars", shape="pane", **{"pass": "cutout"}, hardness=9, tool="pickaxe", mat="metal",
                       color=(26, 30, 28), tags=["hollow", "alien", "fence", "cage"]))
HOLLOW_DOOR = _hv(_add("hollow_door", "Hollow Seal-Door", shape="door", **{"pass": "cutout"},
                       tex={"all": "hollow_door_lo", "top": "hollow_door_up"}, hardness=9, tool="pickaxe", mat="metal",
                       color=(30, 38, 34), tags=["hollow", "alien", "door"]))
HOLLOW_SPINES = _hv(_add("hollow_spines", "Hollow Spines", shape="cross", solid=False, **{"pass": "cutout"}, hardness=1, mat="plant",
                         color=(30, 34, 30), tags=["hollow", "alien", "decor"]))
HOLLOW_STAIRS = _hv(_add("hollow_stairs", "Hollow Stairs", shape="stairs", **{"pass": "opaque"}, tex="hollow_deck", hardness=5,
                         tool="pickaxe", mat="metal", color=(32, 38, 35), tags=["hollow", "alien", "stairs"]))
HOLLOW_SLAB = _hv(_add("hollow_slab", "Hollow Deck Slab", shape="slab", **{"pass": "opaque"}, tex="hollow_deck", hardness=5,
                       tool="pickaxe", mat="metal", color=(32, 38, 35), tags=["hollow", "alien", "slab"]))
HOLLOW_PAD = _hv(_add("hollow_pad", "Harrow Pad", shape="carpet", **{"pass": "opaque"}, hardness=3, tool="pickaxe", mat="metal",
                      light=10, color=(70, 220, 120), tags=["hollow", "alien", "floor", "light"]))
# a conveyor: a full block (items ride on its top; slab-high cells hold items fast - entities._solid), facing (meta & 3) the way
# it carries (sentient/hollow/logistics.py)
HOLLOW_BELT = _hv(cube("hollow_belt", "Hollow Conveyor", tex={"top": "hollow_belt_top", "bottom": "hollow_deck", "side": "hollow_belt_side",
                                                             "front": "hollow_belt_front"},
                       hardness=4, tool="pickaxe", mat="metal", furniture="conveyor", color=(36, 44, 40),
                       tags=["hollow", "alien", "machine"]))
# the gullet swallows what a belt brings it and passes it into a vault beside it
HOLLOW_GULLET = _hv(cube("hollow_gullet", "Hollow Gullet", tex={"top": "hollow_gullet_top", "bottom": "hollow_deck", "side": "hollow_gullet"},
                         hardness=4, tool="pickaxe", mat="metal", container=9, color=(60, 40, 44), tags=["hollow", "alien", "machine"]))
HOLLOW_VAULT = _hv(_add("hollow_vault", "Hollow Ossuary", shape="chest", **{"pass": "opaque"},
                        tex={"all": "hollow_vault", "top": "hollow_vault_top", "front": "hollow_vault_front"}, hardness=5, tool="pickaxe",
                        mat="metal", container=27, furniture="hollow_vault", color=(48, 40, 36), tags=["hollow", "alien", "storage"]))
# the devices: the anchor block of each (sentient/hollow/devices.py), its tile {"type": "hdev", ...} carrying what the browser draws
HOLLOW_DEVICE_DEFS = [
    # kind,     label,                     shape,    colour,          light
    ("berth",   "Transport Rack Berth",    "carpet", (40, 70, 56),    4),
    ("frame",   "Harvest Frame",           "carpet", (34, 40, 36),    5),
    ("cocoon",  "Lithic Cocoon Root",      "carpet", (150, 100, 40),  4),
    ("loom",    "Labor Loom Seat",         "stool",  (40, 36, 40),    3),
    ("memory",  "Memory Loom",             "chair",  (190, 184, 164), 5),
    ("cradle",  "Hush Cradle Cord",        "chain",  (110, 80, 120),  6),
    ("organ",   "Choir Organ Alcove",      "carpet", (190, 180, 160), 6),
    ("dynamo",  "Lumen Dynamo Axle",       "cube",   (30, 40, 34),    8),
    ("maw",     "Sorting Maw",             "carpet", (200, 190, 170), 5),
    ("vine",    "Nutrient Vine",           "chain",  (80, 120, 70),   5),
    ("echo",    "Echo Cistern",            "carpet", (40, 60, 70),    5),
    ("skinvat", "Skin Vat",                "cube",   (120, 90, 80),   7),
    ("rest",    "Rest Niche",              "carpet", (30, 36, 32),    3),
    ("nexus",   "Cantor's Dais",           "carpet", (93, 255, 138),  9),
]
HOLLOW_DEVICE = {}       # kind -> block id
DEVICE_KIND = {}         # block id -> kind


def _hdev(kind, label, shape, colour, light, tag=None, **kw):
    if shape == "chain":
        kw["solid"] = False
    HOLLOW_DEVICE[kind] = _hv(_add("hdev_" + kind, label, shape=shape, **{"pass": "cutout"},
                                   tex={"top": "hdev_top:" + kind, "side": "hdev_side:" + kind, "bottom": "hollow_deck"},
                                   hardness=6, tool="pickaxe", mat="metal", light=light, color=colour, furniture="hdev",
                                   tags=["hollow", "alien", "device", "hollow_device", tag or kind], value=25, **kw))
    DEVICE_KIND[HOLLOW_DEVICE[kind]] = kind


for _k, _label, _shape, _col, _light in HOLLOW_DEVICE_DEFS:
    _hdev(_k, _label, _shape, _col, _light)

# --------------------------------------------------------------------------
# Androids (sentient/androids, docs/androids.md): the machines a head can be fastened into, the dock, the pods and stands of
# the factory and the recycling center, and their three stations.  Appended: ids above never move.  Only existing shapes, so
# the server and the browser collide alike; furniture "amount" is what the chunk mesher leaves out - the machine itself, and
# whoever is in it, is drawn from its tile by web/js/android/fixtures.js.
ANDROID_BLOCKS = []


def _ad(bid_):
    ANDROID_BLOCKS.append(bid_)
    return bid_


ANDROID_DEVICE_DEFS = [
    # kind,              label,                 shape,       solid, colour,          light
    ("android_rack",     "Head Rack",           "chest",     True,  (96, 104, 112),  2),
    ("cortex_terminal",  "Cortex Terminal",     "chest",     True,  (70, 92, 104),   7),
    ("cortex_server",    "Cortex Server",       "chest",     True,  (44, 48, 56),    6),
    ("head_lamp",        "Lamp Post Head",      "pole",      True,  (58, 60, 64),    13),
    ("head_harness",     "Head Harness",        "painting",  False, (96, 62, 40),    0),
    ("head_plinth",      "Exhibition Plinth",   "stool",     True,  (222, 216, 204), 4),
    ("head_sign",        "Talking Sign",        "stool",     True,  (212, 92, 60),   9),
    ("head_turnstile",   "Gatekeeper Post",     "pole",      True,  (80, 86, 94),    5),
    ("head_vendor",      "Vending Head",        "chest",     True,  (176, 44, 52),   9),
    ("head_jukebox",     "Songbox",             "chest",     True,  (150, 82, 44),   10),
    ("head_scarecrow",   "Scarecrow Post",      "pole",      True,  (146, 118, 70),  0),
    ("head_intercom",    "Door Intercom",       "painting",  False, (120, 124, 128), 4),
]
ANDROID_DEVICE = {}
for _k, _label, _shape, _sol, _col, _light in ANDROID_DEVICE_DEFS:
    ANDROID_DEVICE[_k] = _ad(_add(_k, _label, shape=_shape, solid=_sol, **{"pass": "cutout"}, tex="metal_plate", hardness=3.0,
                                  tool="pickaxe", mat="metal", light=_light, color=_col, furniture="amount",
                                  tags=["device", "android", "metal", "machine"], value=30))
# where they recharge; the pod one is sold out of; the bins and rails of a recycler (containers that show what is in them)
CHARGE_DOCK = _ad(_add("charge_dock", "Charging Dock", shape="carpet", **{"pass": "cutout"}, tex="metal_plate", hardness=3.0,
                       tool="pickaxe", mat="metal", light=7, color=(70, 150, 190), furniture="amount",
                       tags=["device", "android", "metal", "machine"], value=26))
ANDROID_POD = _ad(_add("android_pod", "Display Pod", shape="carpet", **{"pass": "cutout"}, tex="metal_plate", hardness=3.0,
                       tool="pickaxe", mat="metal", light=11, color=(210, 224, 232), furniture="amount",
                       tags=["device", "android", "metal", "machine"], value=30))
LIMB_BIN = _ad(_add("limb_bin", "Limb Bin", shape="chest", **{"pass": "cutout"}, tex="metal_plate", hardness=3.0, tool="pickaxe",
                    mat="metal", container=18, color=(112, 84, 60), furniture="amount",
                    tags=["storage", "android", "metal", "industrial"], value=14))
BODY_STAND = _ad(_add("body_stand", "Body Rail", shape="pole", **{"pass": "cutout"}, tex="metal_plate", hardness=3.0, tool="pickaxe",
                      mat="metal", container=1, color=(120, 122, 126), furniture="amount",
                      tags=["storage", "android", "metal", "industrial"], value=14))
LIMB_HEAP = _ad(_add("limb_heap", "Heap of Parts", shape="slab", **{"pass": "cutout"}, tex="metal_plate", hardness=1.5, tool="shovel",
                     mat="metal", container=12, color=(104, 92, 82), furniture="amount",
                     tags=["storage", "android", "metal", "industrial"], value=6))
IRON_POST = _ad(_add("iron_post", "Iron Post", shape="pole", **{"pass": "opaque"}, tex="lamp_post", hardness=2.5, tool="pickaxe",
                     mat="metal", color=(58, 60, 64), tags=["metal", "build", "modern"], value=2))
STATION_DEFS_V3 = [
    ("assembly_cradle", "Assembly Cradle", "roboticist", "Android Factory", (96, 128, 146), "gear"),
    ("android_desk", "Android Sales Desk", "android_dealer", "Android Factory", (74, 96, 132), "relic"),
    ("recycler_press", "Reclamation Press", "recycler", "Android Recycling Center", (124, 78, 48), "gear"),
]
for _k, _label, _prof, _store, _col, _motif in STATION_DEFS_V3:
    STATIONS[_k] = _ad(_add(_k, _label, shape="station", **{"pass": "opaque"},
                            tex={"top": "st_top:" + _k, "bottom": "metal_plate", "side": "st_side:" + _k, "front": "st_front:" + _k},
                            hardness=3, tool="pickaxe", mat="metal", color=_col, station={"profession": _prof, "store": _store, "motif": _motif},
                            container=27, tags=["station", "work", "android"]))
    PROFESSION_TO_STATION.setdefault(_prof, _k)
STATION_DEFS = STATION_DEFS + STATION_DEFS_V3
# the second lot of machines (sentient/androids/device_table.py says what each is).  Appended again: a new one goes at the end of the list
ANDROID_DEVICE_DEFS2 = [
    # kind,              label,                 shape,       solid, colour,          light, value
    ("head_clock",       "Speaking Clock",      "chest",     True,  (92, 54, 32),    0, 58),
    ("head_mirror",      "Honest Mirror",       "chest",     True,  (188, 150, 132), 8, 52),
    ("head_teller",      "Fortune Cabinet",     "chest",     True,  (110, 40, 74),   9, 64),
    ("head_press",       "Daily Head",          "chest",     True,  (66, 70, 76),    3, 84),
    ("head_vane",        "Weathercock",         "pole",      True,  (84, 118, 104),  0, 34),
    ("head_siren",       "Siren Post",          "pole",      True,  (196, 52, 40),   7, 48),
    ("head_switch",      "Switchboard",         "chest",     True,  (98, 62, 38),    5, 78),
    ("head_examiner",    "Examining Lamp",      "stool",     True,  (214, 224, 224), 13, 90),
    ("head_safe",        "Strongbox",           "chest",     True,  (70, 78, 82),    0, 96),
    ("head_mender",      "Mending Machine",     "chest",     True,  (40, 40, 44),    3, 56),
    ("head_appraiser",   "Appraiser's Eye",     "chest",     True,  (58, 76, 64),    4, 74),
    ("head_tutor",       "Lesson Machine",      "chest",     True,  (52, 76, 62),    0, 50),
    ("head_confessor",   "Listening Niche",     "chest",     True,  (124, 120, 112), 8, 60),
    ("head_organ",       "Choir Stall",         "chest",     True,  (88, 52, 36),    4, 110),
    ("head_arcade",      "Penny Champion",      "chest",     True,  (54, 58, 132),   10, 62),
    ("head_striker",     "High Striker",        "chest",     True,  (200, 60, 52),   6, 44),
    ("head_fountain",    "Drinking Fountain",   "chest",     True,  (150, 156, 154), 0, 40),
    ("head_boiler",      "Boiler Face",         "chest",     True,  (86, 60, 48),    9, 66),
    ("head_cradle",      "Cradle Minder",       "chest",     True,  (214, 198, 170), 3, 54),
    ("head_chess",       "Chess Automaton",     "chest",     True,  (86, 48, 32),    2, 98),
    ("head_tank",        "Aquarium Head",       "chest",     True,  (88, 164, 176),  8, 72),
    ("head_planter",     "Flowerpot Head",      "chest",     True,  (168, 96, 64),   0, 24),
    ("head_hatstand",    "Hat Stand",           "pole",      True,  (90, 56, 34),    0, 26),
    ("head_beer",        "Beer Engine",         "chest",     True,  (100, 58, 32),   4, 58),
    ("head_toaster",     "Breakfast Set",       "chest",     True,  (196, 200, 204), 3, 28),
    ("head_range",       "Range Minder",        "chest",     True,  (50, 52, 56),    8, 70),
]
# ... and the third: the ones nobody advertises (sentient/androids/dark_table.py).  Appended to the same list, in this order
ANDROID_DEVICE_DEFS2 += [
    ("head_still",       "Memory Still",        "chest",     True,  (172, 96, 58),   6, 92),
    ("head_minute",      "The Long Minute",     "chest",     True,  (34, 36, 42),    2, 140),
    ("head_tuner",       "Tuning Bench",        "chest",     True,  (196, 192, 178), 4, 150),
    ("head_lethe",       "Lethe Basin",         "chest",     True,  (34, 34, 40),    0, 88),
    ("head_copy",        "Copying Frame",       "chest",     True,  (150, 142, 120), 5, 190),
    ("head_merry",       "Merriment Engine",    "chest",     True,  (196, 60, 60),   9, 60),
    ("head_dreadful",    "The Penny Dreadful",  "chest",     True,  (30, 70, 58),    8, 62),
    ("head_proxy",       "The Scapegoat",       "pole",      True,  (60, 50, 46),    3, 110),
    ("head_dreamer",     "The Headboard",       "chest",     True,  (72, 48, 36),    0, 84),
    ("head_breather",    "The Breather",        "chest",     True,  (170, 150, 142), 4, 130),
    ("head_understudy",  "The Understudy",      "chest",     True,  (120, 92, 70),   0, 48),
    ("head_judas",       "The Kind Voice",      "chest",     True,  (230, 226, 206), 11, 86),
    ("head_grader",      "Grading Arch",        "painting",  False, (120, 128, 132), 6, 120),
    ("head_trough",      "Trough Caller",       "chest",     True,  (118, 122, 120), 0, 72),
    ("head_vat",         "The Vat Nurse",       "chest",     True,  (196, 120, 70),  10, 170),
    ("head_furnace",     "The Reader of Names", "chest",     True,  (110, 62, 48),   12, 96),
    ("head_knell",       "The Knell",           "pole",      True,  (128, 100, 52),  0, 118),
    ("head_overseer",    "The Overseer",        "pole",      True,  (80, 84, 80),    13, 90),
    ("head_ear",         "The Walled Ear",      "chest",     True,  (134, 126, 116), 0, 36),
    ("head_loyal",       "The Loyal Voice",     "chest",     True,  (60, 70, 92),    6, 82),
    ("head_saint",       "The Weeping Saint",   "chest",     True,  (206, 170, 84),  9, 130),
    ("head_pawn",        "The Guarantor",       "chest",     True,  (62, 62, 66),    0, 88),
    ("head_judge",       "The Magistrate",      "chest",     True,  (78, 48, 32),    0, 110),
    ("head_loom",        "Nerve Loom",          "chest",     True,  (96, 78, 88),    3, 124),
    ("head_scraper",     "Boot Scraper",        "carpet",    False, (62, 58, 54),    0, 16),
    ("head_trophy",      "Talking Trophy",      "painting",  False, (104, 70, 44),   0, 34),
    ("head_numbers",     "Numbers Station",     "chest",     True,  (120, 122, 118), 5, 104),
    ("head_litany",      "The Litany",          "pole",      True,  (44, 44, 50),    4, 160),
    ("head_herald",      "The Herald",          "chest",     True,  (44, 34, 30),    7, 150),
    ("head_threnody",    "The Threnody",        "chest",     True,  (58, 48, 52),    3, 170),
]
for _k, _label, _shape, _sol, _col, _light, _val in ANDROID_DEVICE_DEFS2:
    ANDROID_DEVICE[_k] = _ad(_add(_k, _label, shape=_shape, solid=_sol, **{"pass": "cutout"}, tex="metal_plate", hardness=3.0,
                                  tool="pickaxe", mat="metal", light=_light, color=_col, furniture="amount", container=18 if _k == "head_safe" else 0,
                                  tags=["device", "android", "metal", "machine"], value=_val))

# --------------------------------------------------------------------------
# The factory's 33 kinds of device (sentient/hollow, docs/hollow-kinds/), in the registry's order (hollow/kspec), and the
# socket of their further places.  They stand here, behind the androids' machines, and not with the 14 above: a saved chunk
# holds bare ids, so ids above never move, and a new block of any kind goes behind these.  A kind whose row is not live yet
# (sentient/hollow/kindspec.py) has its block here and no device in any hive.
HOLLOW_DEVICE_DEFS2 = [
    # kind,          label,                   shape,    colour,          light
    ("carousel",    "Grading Carousel",      "cube",   (40, 46, 42),    6),
    ("tally",       "Tally Spindle",         "cube",   (70, 90, 80),    7),
    ("shelfward",   "Shelf Ward Tier",       "carpet", (40, 34, 32),    3),
    ("censer",      "Lull Censer",           "cube",   (60, 50, 70),    4),
    ("carillon",    "Calling Carillon",      "cube",   (190, 180, 160), 4),
    ("lavage",      "Lavage Colonnade",      "carpet", (36, 44, 42),    4),
    ("drover",      "Drover's Ring",         "cube",   (180, 170, 150), 4),
    ("consoler",    "Consoler",              "stool",  (196, 132, 64),  5),
    ("mimic",       "Mimic Glass",           "stool",  (40, 60, 58),    4),
    ("lexicon",     "Lexicon Well",          "chair",  (170, 160, 140), 4),
    ("ignition",    "Spark Gallery",         "stool",  (196, 150, 70),  5),
    ("lung",        "Choir Lung",            "chair",  (120, 110, 110), 5),
    ("orrery",      "Haem Orrery",           "carpet", (46, 70, 56),    5),
    ("spinneret",   "Clot Spinneret",        "carpet", (150, 110, 100), 4),
    ("thorn",       "Fever Thorn",           "chair",  (40, 34, 30),    5),
    ("bellows",     "Ichor Bellows",         "carpet", (60, 80, 60),    4),
    ("bloom",       "Root Bloom",            "carpet", (120, 140, 110), 5),
    ("orchard",     "Replenishment Orchard", "chair",  (160, 150, 130), 4),
    ("arbour",      "Mending Arbour",        "carpet", (200, 170, 110), 5),
    ("inmost",      "Inmost Heart",          "cube",   (110, 30, 40),   6),
    ("lattice",     "Reckoning Lattice",     "chair",  (190, 184, 164), 6),
    ("murmur",      "Murmur Conduit",        "stool",  (150, 120, 130), 3),
    ("galvanic",    "Galvanic String",       "stool",  (40, 60, 50),    5),
    ("stepmill",    "Endless Stair",         "cube",   (50, 46, 44),    4),
    ("galley",      "Galley",                "stool",  (60, 44, 36),    4),
    ("yoke",        "Twin Yoke",             "cube",   (190, 180, 160), 4),
    ("palate",      "Palate",                "chair",  (110, 90, 80),   4),
    ("somnarium",   "Somnarium",             "carpet", (50, 50, 70),    4),
    ("mindseye",    "Mind's-Eye Lathe",      "chair",  (210, 200, 180), 5),
    ("mirrorhands", "Mirror Hands",          "stool",  (50, 60, 70),    4),
    ("throatway",   "Throatway Station",     "carpet", (196, 132, 44),  5),
    ("vigil",       "Vigil Lantern",         "carpet", (46, 96, 66),    6),
    ("ganglion",    "Ganglion",              "stool",  (200, 200, 210), 5),
]
# bare: the browser leaves the block undrawn once a model of its kind stands in its place (web/js/hollow/devices.js; until
# then, or when the model fails, it draws it) - it is as solid, to be picked, outlined and broken as ever.  The factory's
# kinds, the Works' and their sockets: their models are the whole machine; the 14 of old are drawn over their blocks
for _k, _label, _shape, _col, _light in HOLLOW_DEVICE_DEFS2:
    _hdev(_k, _label, _shape, _col, _light, bare=True)
# a device's further place or console: the browser draws the device over it, its tile {"type": "hpart", "dev": id} names it
HOLLOW_SOCKET = _hv(_add("hollow_socket", "Hollow Socket", shape="stool", **{"pass": "cutout"},
                         tex={"top": "hdev_top:socket", "side": "hdev_side:socket", "bottom": "hollow_deck"},
                         hardness=6, tool="pickaxe", mat="metal", light=2, color=(36, 40, 38), furniture="hdev", bare=True,
                         tags=["hollow", "alien", "hollow_socket"]))

# --------------------------------------------------------------------------
# The kit (sentient/world/kit.py, docs/kit.md): one block a kind, whose meta carries its facing and which of its variants it
# is.  Appended, in the order of its table: a new kind goes at the end there.
KIT_ID = {}              # kind -> block id
GONE = []                # block ids of kinds that were taken out again: air, wherever one is still met


def _kit(defs):
    for d in defs:
        if d.get("gone"):                 # (its number alone is kept: kit.py gone())
            GONE.append(_add("k_" + d["kind"], "", shape="none", solid=False, opaque=False, **{"pass": "none"}, tex="stone", hardness=0, mat="air", color=(0, 0, 0), replaceable=True, tags=["gone"]))
            continue
        KIT_ID[d["kind"]] = _add("k_" + d["kind"], d["label"], shape="kit", solid=bool(d["boxes"]), opaque=False, **{"pass": "opaque"},
                                 tex=d["tex"], hardness=d["hardness"], tool=d["tool"], mat=d["mat"], light=d["light"], color=d["color"],
                                 furniture=d["furniture"], container=d["container"], value=d["value"], climb=False,
                                 tags=list(d["tags"]) + ["kit"], kit=d["kind"], vt=d["vt"], boxes=d["boxes"], use=d["use"],
                                 mount=d["mount"], seat=d["seat"], tall=d["tall"], top=d["top"], conn=d["conn"], walk=d["walk"], **({"wet": True} if d["wet"] else {}))


_kit(KIT.DEFS[:KIT.FIRST])
# A wall inside a building: plastered, and finished on every side it shows (kit.py finish(): its meta's face says nothing)
INNER_WALL = _add("inner_wall", "Inner Wall", tex="plaster:white", hardness=1.2, tool="pickaxe", mat="stone", color=(232, 228, 218), tags=["build", "plaster"])
_kit(KIT.DEFS[KIT.FIRST:KIT.SECOND])
# Half steps of the ground and of every paving: streets climb by them (build/city4.py).  STEP_OF: a paving -> its half step
STEP_OF = {}
for _m in ("asphalt", "sidewalk", "cobble_road", "gravel", "path", "sandstone", "sandstone_bricks", "stone_bricks", "limestone_bricks", "mossy_cobblestone", "cracked_earth",
           "metal_plate", "basalt_bricks", "ancient_tiles", "marble_tiles", "polished_granite", "coarse_dirt", "grass", "planks_oak", "planks_dark", "bricks", "moss_block", "podzol",
           "sand", "dirt", "dry_grass", "snow_block", "mosaic_tiles"):
    _q = BLOCKS[BY_NAME[_m]["id"]]
    STEP_OF[_q["id"]] = _add("step_" + _m, _q["label"] + " Step", shape="slab", **{"pass": "opaque"}, tex=dict(_q["tex"]) if isinstance(_q["tex"], dict) else _q["tex"], hardness=_q["hardness"],
                             tool=_q["tool"], mat=_q["mat"], color=_q["color"], tint=_q["tint"], tags=[t_ for t_ in _q["tags"] if t_ in ("natural", "road")] + ["slab", "step"])
# The machine blight (world/blight4.py): ground that has turned to plate and gristle, ribs of it, veins of what still burns in it
_add("blight_hide", "Blighted Hide", tex="blight:hide", hardness=2.4, tool="pickaxe", mat="stone", color=(46, 44, 46), tags=["natural", "blight"])
_add("blight_sinew", "Blighted Sinew", tex="blight:sinew", hardness=1.4, tool="shovel", mat="cloth", color=(104, 52, 46), tags=["natural", "blight"])
_add("blight_bone", "Blighted Bone", tex="blight:bone", hardness=2.6, tool="pickaxe", mat="stone", color=(176, 164, 138), tags=["natural", "blight"])
_add("blight_vein", "Burning Vein", tex="blight:vein", hardness=2.4, tool="pickaxe", mat="stone", light=7, color=(214, 96, 34), tags=["natural", "blight"])
_kit(KIT.DEFS[KIT.SECOND:KIT.THIRD])
# what is painted on a road goes on over its steps (the browser turns the paint along the street: mesher_worker.js roadTurn)
for _m in ("asphalt_line_yellow", "asphalt_line_white", "asphalt_zebra"):
    _q = BLOCKS[BY_NAME[_m]["id"]]
    STEP_OF[_q["id"]] = _add("step_" + _m, _q["label"] + " Step", shape="slab", **{"pass": "opaque"}, tex=dict(_q["tex"]) if isinstance(_q["tex"], dict) else _q["tex"], hardness=_q["hardness"],
                             tool=_q["tool"], mat=_q["mat"], color=_q["color"], tags=["road", "slab", "step"])
_kit(KIT.DEFS[KIT.THIRD:KIT.FOURTH])
# --------------------------------------------------------------------------
# The reclamation plants (sentient/androids/plant, docs/recycling.md): what their machines are as far as a body is concerned.  The machine
# itself, its belts and whatever is on them are drawn by web/js/android/plant/ from the plant's own layout, so none of these is drawn as a
# block ("amount").  shape "hull": the boxes are given here and go to the browser with the registry; `walk`: people step over it
PLANT_BLOCKS = []


def _pl(name, label, boxes, **kw):
    q = _add(name, label, shape="hull" if boxes else "none", solid=bool(boxes), opaque=False, **{"pass": "cutout" if boxes else "none"}, tex="metal_plate", mat="metal", tool="pickaxe",
             furniture="amount", boxes=tuple(boxes), **dict({"hardness": 22.0, "color": (84, 72, 62), "value": 4, "drops": "scrap_metal", "tags": ["plant", "metal", "machine"]}, **kw))
    PLANT_BLOCKS.append(q)
    return q


PLANT_HULL = _pl("plant_hull", "Machine", [(0.0, 0.0, 0.0, 1.0, 1.0, 1.0)])
PLANT_BELT = _pl("plant_belt", "Conveyor Belt", [(0.0, 0.0, 0.0, 1.0, 0.9, 1.0)], hardness=9.0, color=(60, 60, 64))
PLANT_SILL = _pl("plant_sill", "Conveyor Bed", [(0.0, 0.0, 0.0, 1.0, 0.25, 1.0)], hardness=9.0, color=(60, 60, 64), walk=True)
# a belt on trestles: how high its top is in its cell, in quarters
PLANT_SLAT = tuple(_pl("plant_slat_%d" % _i, "Conveyor Belt", [(0.0, max(0.0, _i * 0.25 - 0.3), 0.0, 1.0, _i * 0.25, 1.0)], hardness=9.0, color=(60, 60, 64)) for _i in (1, 2, 3, 4))
PLANT_CUBE = _pl("plant_cube", "Cube", [(0.03, 0.0, 0.03, 0.97, 0.96, 0.97)], hardness=16.0, color=(120, 112, 104))
PLANT_STOP = _pl("plant_stop", "Emergency Stop", [(0.31, 0.0, 0.31, 0.69, 1.0, 0.69)], hardness=5.0, color=(214, 60, 40), light=3)
PLANT_LIGHT = _pl("plant_light", "Glow", (), hardness=0.0, light=14, replaceable=True, color=(255, 170, 90), value=0)
PLANT_BATH = _pl("plant_bath", "Molten Metal", (), hardness=0.0, light=15, replaceable=True, color=(255, 120, 30), value=0, damage=8)
_kit(KIT.DEFS[KIT.FOURTH:KIT.FIFTH])
# the Works (docs/hollow-kinds/): the eight machines of the factory's transport and the litters' steps, in the registry's order,
# ids 993-1001 - behind all there was when they came, so their ids follow no rule: a kind's block is HOLLOW_DEVICE[kind], or bid("hdev_" + kind).
# Their tag is "works", never the kind's own key as above: "litter" is what lies on a wood's floor (sim/explorers.PLANTS)
HOLLOW_WORKS_DEFS = [
    ("shunt",       "Shunt",                 "cube",   (186, 176, 150), 5),
    ("hoist",       "Marrow Hoist",          "cube",   (72, 62, 54),    4),
    ("reacher",     "Reacher",               "cube",   (58, 66, 62),    4),
    ("stacks",      "Ossuary Stacks",        "cube",   (178, 166, 138), 3),
    ("decanter",    "Decanter",              "cube",   (84, 104, 82),   5),
    ("sorter",      "Sorting Crown",         "cube",   (150, 140, 116), 6),
    ("packer",      "Packer",                "cube",   (44, 48, 46),    5),
    ("press",       "Husk Press",            "cube",   (62, 46, 34),    4),
    ("litter",      "Litter",                "carpet", (164, 150, 126), 5),
]
for _k, _label, _shape, _col, _light in HOLLOW_WORKS_DEFS:
    _hdev(_k, _label, _shape, _col, _light, tag="works", bare=True)
_kit(KIT.DEFS[KIT.FIFTH:])
for _d in KIT.DEFS:
    if _d["pair"]:
        BLOCKS[KIT_ID[_d["kind"]]]["pair"] = KIT_ID[_d["pair"]]

NUM_BLOCKS = len(BLOCKS)
assert NUM_BLOCKS < 65535

# Fast lookup tables (lists indexed by id)
SOLID = [b["solid"] for b in BLOCKS]
OPAQUE = [b["opaque"] for b in BLOCKS]
SHAPE = [b["shape"] for b in BLOCKS]
LIGHT = [b["light"] for b in BLOCKS]
HARDNESS = [b["hardness"] for b in BLOCKS]
REPLACEABLE = [b["replaceable"] for b in BLOCKS]
CLIMB = [b["climb"] for b in BLOCKS]
IS_LIQUID = [b["shape"] == "liquid" or bool(b.get("wet")) for b in BLOCKS]       # (what grows under water stands in it: its cell is water)
WET = [bool(b.get("wet")) for b in BLOCKS]
WATERY = frozenset([BY_NAME["water"]["id"]] + [b["id"] for b in BLOCKS if b.get("wet")])
IS_LEAVES = ["leaves" in b["tags"] for b in BLOCKS]
IS_COVER = [("cover" in b["tags"] or "foliage" in b["tags"]) for b in BLOCKS]
IS_DOOR = [b["shape"] == "door" for b in BLOCKS]
IS_STATION = [b["station"] is not None for b in BLOCKS]
IS_FENCE_LIKE = [b["shape"] in ("fence", "wall", "pane", "gate") for b in BLOCKS]
CONTAINER = [b["container"] for b in BLOCKS]
FURNITURE = [b["furniture"] for b in BLOCKS]
COLOR = [b["color"] for b in BLOCKS]
IS_KIT = [b["shape"] == "kit" for b in BLOCKS]
TALL = [bool(b.get("tall")) for b in BLOCKS]                     # two cells high from its own: nothing goes in the cell above it
# furniture nobody walks over, however low it is (a low table, a grate of embers): navigation goes round it (ai/nav.py)
NO_STEP = [b["shape"] in ("kit", "hull") and bool(b["boxes"]) and not b.get("walk") for b in BLOCKS]
FLAT = [b["shape"] == "kit" and bool(b.get("walk")) for b in BLOCKS]          # ... and what one does walk over: rugs, mats, cables, cushions
SEAT = [b.get("seat") for b in BLOCKS]                           # how high one sits on it (kit seats; the older shapes: sim/interact.py SEAT_H)
PAIR = [b.get("pair") or 0 for b in BLOCKS]                      # what it turns into when switched, 0: nothing


# a wall whose room side can be finished, a floor whose underside can be a ceiling (kit.py finish(), ceiling()): the browser draws that
# side in the finish
_FLOORS = ("parquet", "marble_tiles", "checker_tiles", "ceramic_tiles", "terrazzo", "mosaic_tiles", "ancient_tiles", "polished_granite", "porcelain", "stone_bricks", "wood_panel",
           "concrete_gray", "metal_plate", "jade_block", "planks_oak", "planks_pine", "planks_dark", "planks_birch", "planks_acacia", "planks_jungle", "planks_redwood", "planks_cherry")
FINISHABLE = [b["shape"] == "cube" and b["opaque"] and ("build" in b["tags"] or b["name"] in _FLOORS) and "log" not in b["tags"] and "front" not in b["tex"]
              and not b["station"] and b["furniture"] is None and not b["container"] for b in BLOCKS]


def bid(name):
    return BY_NAME[name]["id"]


def stair_corner(f, up, get):
    """How stairs facing f (their high side there; up: hung upside down) turn at a corner: 0 straight, 1 / 2 an inner corner to the left /
    right, 3 / 4 an outer one - bits 3-5 of their meta.  get(dx, dz) -> (block id, meta) beside them."""
    def st(d):
        i, m = get(*DIRS[d & 3])
        return (m & 3) if i and SHAPE[i] == "stairs" and bool(m & 4) == bool(up) else None

    def other(d):
        return st(d) != f
    a = st(f)
    if a is not None and (a - f) & 1 and other(a + 2):
        return 3 if a == (f + 3) & 3 else 4
    c = st(f + 2)
    if c is not None and (c - f) & 1 and other(c):
        return 1 if c == (f + 3) & 3 else 2
    return 0


def block_name(i):
    if 0 <= i < NUM_BLOCKS:
        return BLOCKS[i]["name"]
    return "air"


# --------------------------------------------------------------------------
# Collision shapes. neighbor(dx, dz) -> block id at same y used for fence-like
# connections. Returns list of (x0, y0, z0, x1, y1, z1) in block-local space.
_PANEL = 3.0 / 16.0


def _side_box(side, thick):
    if side == N:
        return (0.0, 0.0, 0.0, 1.0, 1.0, thick)
    if side == S:
        return (0.0, 0.0, 1.0 - thick, 1.0, 1.0, 1.0)
    if side == E:
        return (1.0 - thick, 0.0, 0.0, 1.0, 1.0, 1.0)
    return (0.0, 0.0, 0.0, thick, 1.0, 1.0)


def _half(side, y0, y1):
    """The half of a cell against one of its sides."""
    if side == N:
        return (0.0, y0, 0.0, 1.0, y1, 0.5)
    if side == S:
        return (0.0, y0, 0.5, 1.0, y1, 1.0)
    if side == E:
        return (0.5, y0, 0.0, 1.0, y1, 1.0)
    return (0.0, y0, 0.0, 0.5, y1, 1.0)


def _meet(a, b_):
    return (max(a[0], b_[0]), max(a[1], b_[1]), max(a[2], b_[2]), min(a[3], b_[3]), min(a[4], b_[4]), min(a[5], b_[5]))


def _connects(nid):
    if nid <= 0 or nid >= NUM_BLOCKS:
        return False
    if IS_FENCE_LIKE[nid]:
        return True
    return OPAQUE[nid] and SHAPE[nid] in ("cube", "station")


def collision_boxes(block_id, meta, neighbor=None):
    shape = SHAPE[block_id]
    if not SOLID[block_id]:
        return ()
    if shape in ("cube", "station"):
        return ((0.0, 0.0, 0.0, 1.0, 1.0, 1.0),)
    if shape == "kit":
        return KIT.kit_boxes(BLOCKS[block_id], meta)
    if shape == "hull":
        return BLOCKS[block_id]["boxes"]
    if shape == "slab":
        if meta & 1:
            return ((0.0, 0.5, 0.0, 1.0, 1.0, 1.0),)
        return ((0.0, 0.0, 0.0, 1.0, 0.5, 1.0),)
    if shape == "stairs":
        f = meta & 3
        up = meta & 4
        y0, y1 = (0.5, 1.0) if up else (0.0, 0.5)
        sy0, sy1 = (0.0, 0.5) if up else (0.5, 1.0)
        base = (0.0, y0, 0.0, 1.0, y1, 1.0)
        step = _half(f, sy0, sy1)
        corner = (meta >> 3) & 7
        if corner == 0 or corner > 4:
            return (base, step)
        side = _half((f + (3 if corner & 1 else 1)) & 3, sy0, sy1)
        if corner > 2:                                                   # an outer corner: the quarter both halves share
            return (base, _meet(step, side))
        return (base, step, _meet(_half((f + 2) & 3, sy0, sy1), side))   # an inner one: the step and the quarter behind it
    if shape in ("farmland",):
        return ((0.0, 0.0, 0.0, 1.0, 15.0 / 16.0, 1.0),)
    if shape == "carpet":
        return ((0.0, 0.0, 0.0, 1.0, 1.0 / 16.0, 1.0),)
    if shape == "plate":
        return ((0.0, 0.0, 0.0, 1.0, 3.0 / 16.0, 1.0),)           # the NPC Display Stand (web/js/shapes.js: the same box)
    if shape == "layer":
        h = (meta & 7) / 8.0
        if h <= 0:
            return ()
        return ((0.0, 0.0, 0.0, 1.0, h, 1.0),)
    if shape == "bed":
        return ((0.0, 0.0, 0.0, 1.0, 9.0 / 16.0, 1.0),)
    if shape == "chest":
        return ((1 / 16.0, 0.0, 1 / 16.0, 15 / 16.0, 14 / 16.0, 15 / 16.0),)
    if shape == "table":
        t = 2.0 / 16.0
        return ((0.0, 13.0 / 16.0, 0.0, 1.0, 1.0, 1.0),
                (0.0, 0.0, 0.0, t, 13 / 16.0, t), (1 - t, 0.0, 0.0, 1.0, 13 / 16.0, t),
                (0.0, 0.0, 1 - t, t, 13 / 16.0, 1.0), (1 - t, 0.0, 1 - t, 1.0, 13 / 16.0, 1.0))
    if shape in ("chair", "pew", "sofa"):
        f = meta & 3
        seat = (1 / 16.0, 0.0, 1 / 16.0, 15 / 16.0, 0.5, 15 / 16.0) if shape == "chair" else (0.0, 0.0, 0.0, 1.0, 0.5, 1.0)
        # backrest sits on the side opposite to where the sitter faces
        back_side = (f + 2) % 4
        bx = _side_box(back_side, 3.0 / 16.0)
        back = (bx[0], 0.5, bx[2], bx[3], 1.0 if shape != "sofa" else 0.875, bx[5])
        return (seat, back)
    if shape == "stool":
        return ((3 / 16.0, 0.0, 3 / 16.0, 13 / 16.0, 10 / 16.0, 13 / 16.0),)
    if shape == "bench":
        return ((0.0, 0.0, 2 / 16.0, 1.0, 0.5, 14 / 16.0),)
    if shape == "toilet":
        return ((3 / 16.0, 0.0, 3 / 16.0, 13 / 16.0, 12 / 16.0, 13 / 16.0),)
    if shape == "bathtub":
        return ((0.0, 0.0, 0.0, 1.0, 10 / 16.0, 1.0),)
    if shape == "cactus":
        return ((1 / 16.0, 0.0, 1 / 16.0, 15 / 16.0, 1.0, 15 / 16.0),)
    if shape in ("lamp_post", "pole", "signal"):
        return ((6 / 16.0, 0.0, 6 / 16.0, 10 / 16.0, 1.0, 10 / 16.0),)
    if shape in ("brazier", "campfire"):
        return ((2 / 16.0, 0.0, 2 / 16.0, 14 / 16.0, 12 / 16.0, 14 / 16.0),)
    if shape == "potted":
        return ((5 / 16.0, 0.0, 5 / 16.0, 11 / 16.0, 7 / 16.0, 11 / 16.0),)
    if shape == "gravestone":
        f = meta & 3
        if f in (N, S):
            return ((2 / 16.0, 0.0, 6 / 16.0, 14 / 16.0, 15 / 16.0, 10 / 16.0),)
        return ((6 / 16.0, 0.0, 2 / 16.0, 10 / 16.0, 15 / 16.0, 14 / 16.0),)
    if shape == "pipe":
        ax = meta & 3
        a, b = 5 / 16.0, 11 / 16.0
        if ax == 1:
            return ((0.0, a, a, 1.0, b, b),)
        if ax == 2:
            return ((a, a, 0.0, b, b, 1.0),)
        return ((a, 0.0, a, b, 1.0, b),)
    if shape == "ladder":
        # meta = direction the ladder faces; the panel rests against the wall behind it
        return (_side_box((meta + 2) & 3, _PANEL),)
    if shape == "door":
        f = meta & 3
        if meta & 4:  # open: panel swings to the hinge side
            side = (f + (1 if (meta & 8) else 3)) % 4
            return (_side_box(side, _PANEL),)
        return (_side_box(f, _PANEL),)
    if shape == "floodgate":
        if meta & 4:
            return ()
        return ((0.0, 0.0, 0.0, 1.0, 1.0, 1.0),)
    if shape == "gate":
        if meta & 4:
            return ()
        if meta & 1:  # axis along z -> blocks east-west travel
            return ((6 / 16.0, 0.0, 0.0, 10 / 16.0, 1.5, 1.0),)
        return ((0.0, 0.0, 6 / 16.0, 1.0, 1.5, 10 / 16.0),)
    if shape in ("fence", "wall", "pane"):
        if shape == "fence":
            a, b, h = 6 / 16.0, 10 / 16.0, 1.5
        elif shape == "wall":
            a, b, h = 4 / 16.0, 12 / 16.0, 1.5
        else:
            a, b, h = 7 / 16.0, 9 / 16.0, 1.0
        boxes = [(a, 0.0, a, b, h, b)]
        if neighbor is not None:
            if _connects(neighbor(0, -1)):
                boxes.append((a, 0.0, 0.0, b, h, a))
            if _connects(neighbor(0, 1)):
                boxes.append((a, 0.0, b, b, h, 1.0))
            if _connects(neighbor(1, 0)):
                boxes.append((b, 0.0, a, 1.0, h, b))
            if _connects(neighbor(-1, 0)):
                boxes.append((0.0, 0.0, a, a, h, b))
        return tuple(boxes)
    # cross, crop, flower, torch, lantern, liquid, sign, painting, vine, chain ...
    return ()


def top_height(block_id, meta):
    """Height of the walkable top surface of a block (0..1.5), or None."""
    boxes = collision_boxes(block_id, meta)
    if not boxes:
        return None
    return max(b[4] for b in boxes)


def client_registry():
    """Compact registry sent to the browser client."""
    out = []
    for b in BLOCKS:
        out.append({
            "id": b["id"], "name": b["name"], "label": b["label"], "shape": b["shape"],
            "solid": b["solid"], "opaque": b["opaque"], "pass": b["pass"], "tex": b["tex"],
            "hardness": b["hardness"], "tool": b["tool"], "light": b["light"], "tint": b["tint"],
            "mat": b["mat"], "color": b["color"], "climb": b["climb"], "tags": b["tags"],
            "station": b["station"], "container": b["container"], "furniture": b["furniture"],
            "damage": b["damage"], "replaceable": b["replaceable"],
        })
        if b.get("bare"):
            out[-1]["bare"] = 1
        if FINISHABLE[b["id"]]:
            out[-1]["fin"] = 2 if b["id"] == INNER_WALL else 1
        if b["shape"] == "hull":
            out[-1]["boxes"] = b["boxes"]
        if b["shape"] == "kit":
            out[-1].update({k: b[k] for k in ("kit", "vt", "boxes", "mount", "conn", "top") if b[k]})
            if b.get("tall"):
                out[-1]["tall"] = 1
            if b.get("pair"):
                out[-1]["pair"] = b["pair"]
            if b.get("use"):
                out[-1]["use"] = b["use"]
            if b.get("wet"):
                out[-1]["wet"] = 1
    return out
