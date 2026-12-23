"""The procedural arsenal: every gun, blade, prod and whip in the world is generated, Borderlands-style, from a seed.

A weapon is a *manufacturer* (who made it - each people of the world has its own makers, with their own look, palette,
habits and failings) x an *archetype* (pistol, rifle, shotgun, railgun, shock stick, whip...) x *parts* (barrel, muzzle,
magazine, stock, sight, grip, underbarrel, extras) x a *rarity* x *traits* x an *element* x a *finish* (palette
variant, pattern, wear).  Parts and traits change the numbers as well as the look, so no two weapons are the same: with
eight makers, twenty-two archetypes, ~10 parts of 3-10 variants each, four palettes per maker, nine patterns, five
rarities, fifteen traits and six elements there are well over a billion combinations before the stats roll at all.

An instance is an ordinary item instance whose key is the archetype's base item (wpn_pistol, wpn_rifle...), carrying its
whole generated spec in "w" - so every system that moves items (inventories, chests, shops, drops, trades, saves) moves
weapons too, and the browser builds the voxel model, the icon, the projectiles and the animations from "w" alone:

    {"k": "wpn_rifle", "n": 1, "d": durability, "value": price, "name": "Scorched Rustjaw Rifle", "ld": rounds loaded,
     "w": {"v": 1, "id": "1f3a9c02", "s": seed, "f": maker, "a": archetype, "r": rarity 0..4, "lv": tech 0..1,
           "pal": {"p": [...], "s": [...], "d": [...], "m": [...], "w": [...], "a": [...], "g": glow|None},
           "pt": {"bdy", "bar", "mz", "mag", "stk", "sgt", "grp", "und", "x": [extras]},
           "pat": finish, "wr": wear 0..1, "sz": length scale, "el": element|None, "tr": [traits],
           "pc": projectile colour, "st": {stats...}, "nm": name, "mf": maker name, "fl": flavour|None}}

Stats (st): dmg (per projectile), dt (damage type: sentient/life/wounds.py), pel (projectiles a shot), rof (shots a
second), auto, mag, rl (reload seconds), spr / ads (spread in degrees, hip / aimed), rng (effective range m), rec
(recoil, degrees of kick), wt (kg), noise (0..1.3: how far a shot is heard), ammo (item key or None), skill (the skill
that governs it), hand (how it is held: sentient/ai/weaponmind.py and web/js/weapons), reach / spd (melee), jam (per
shot), chg (charge seconds), pen (armour penetration 0..1), el / elp / eld (element, its chance and its strength), shk
(shock power 0..1), cpr (how hard it is to operate 0..1: who can work it - ai/weaponmind.py competence), tech (the
technology it belongs to), dur (durability), bleed (bleeding multiplier), stun.
"""
import math
import random

from ..core.rng import hash64

GEN_VERSION = 1

# --------------------------------------------------------------------------------------------- palettes
# Ramps run dark -> light (the texture painter picks texels along them).  Sampled from the concept art in
# weapon_concept_images/ (each faction's sheet and pieces, weapon pixels only).
def _r(*c):
    return list(c)


PAL = {
    # Ashen Scrapworks (concept_weapons_scrap_00): copper frames over plum panels, charcoal grips and magazines
    "scrap_copper_plum": {"p": _r("#3e1a16", "#572620", "#682e25", "#7a3e30", "#8d5039", "#a26644", "#c88f58"),
                          "s": _r("#241617", "#311e23", "#3c242c", "#462531", "#542c3b", "#70444c"),
                          "d": _r("#151314", "#1f1d1f", "#2a2a2e", "#38383c", "#4a4a50", "#5c5c62"),
                          "m": _r("#241f1d", "#302926", "#413935", "#584e48", "#6e655e", "#8a8079"),
                          "w": _r("#1f110a", "#2c1812", "#3a2016", "#4a2a1c", "#5a3424"),
                          "a": _r("#8a7268", "#af958c", "#d7cbc8"), "l": _r("#332a27", "#453936", "#594a46", "#6d5c57", "#83706a", "#9c8780", "#b8a29a"),
                          "g": None},
    # (concept_shotgun_scrap_00): the same copper, gold where the light is on it and red beneath, on black iron
    "scrap_copper_iron": {"p": _r("#4e2420", "#5c2a20", "#6e372d", "#7d4c31", "#88573d", "#93683f", "#ab7f4a", "#f6c476"),
                          "s": _r("#1b1714", "#26211d", "#332c27", "#443a33", "#5a4e46"),
                          "d": _r("#0f0e0d", "#171413", "#201c19", "#2b2521", "#39322d"),
                          "m": _r("#0d0c0b", "#161312", "#1e1a17", "#2b2521", "#3d332d", "#4c443f", "#5a4f48"),
                          "w": _r("#170a06", "#220f0a", "#2c1610", "#371e15", "#47291d"),
                          "a": _r("#a5573e", "#c28a53", "#e8b468"), "g": None},
    # (concept_pistol_scrap_00): gunmetal with burnt-orange rust panels
    "scrap_rust": {"p": _r("#1c1917", "#262321", "#322b28", "#423936", "#524842", "#5f554e", "#766a62"),
                   "s": _r("#561a10", "#6a2117", "#7f2c08", "#8f3a14", "#a24a1a", "#bf602c", "#dc8040"),
                   "d": _r("#141110", "#1b1816", "#24201d", "#2e2926", "#3b3430"),
                   "m": _r("#262321", "#322b28", "#423936", "#524842", "#655a52", "#7c7067"),
                   "w": _r("#18100d", "#1c1510", "#231914", "#281c15", "#2e2119", "#37281f", "#42311f"),
                   "a": _r("#a44c1f", "#d05818", "#e8783a"), "l": _r("#33261e", "#49372d", "#5c4a3f", "#74584a", "#867365", "#a5836f", "#bd9a86"),
                   "g": None, "fr": ["s", "p"]},
    # (concept_rifle_scrap_00): black iron split by glowing slag
    "scrap_molten": {"p": _r("#1a1715", "#24201d", "#292522", "#302b28", "#37312d", "#45403b", "#5b5350"),
                     "s": _r("#1a1715", "#24201d", "#302b28", "#3f3a37"),
                     "d": _r("#110f0e", "#181513", "#211d1b", "#2a2522", "#35302c"),
                     "m": _r("#24201d", "#302b28", "#3f3a37", "#4c4741", "#5b5350", "#766c67"),
                     "w": _r("#1c100a", "#22130d", "#2e1610", "#351812", "#3d1c16", "#432019", "#4c2420"),
                     "a": _r("#5e0a02", "#7f0a00", "#a02a08", "#c85a18"), "l": _r("#2c2724", "#37312d", "#3f3a37", "#4c4741", "#5b5350", "#665d58", "#766c67"),
                     "g": "#ff5a1a"},
    # (concept_spear_scrap_00): bare scavenged steel and bone
    "scrap_bare": {"p": _r("#1a1715", "#201c19", "#26221f", "#2e2622", "#3a312c", "#453932", "#56473f"),
                   "s": _r("#26221f", "#322b27", "#453932", "#56473f", "#6a5a50"),
                   "d": _r("#110f0e", "#181513", "#201c19", "#2a2521", "#352e2a"),
                   "m": _r("#25221f", "#342e28", "#433b37", "#4c4340", "#61554f", "#76675e", "#8a7b72"),
                   "w": _r("#1c100d", "#251511", "#2b1910", "#341f16", "#3a241a", "#40281c", "#4a3022"),
                   "a": _r("#605148", "#8a7a6a", "#b0a090"), "l": _r("#33261e", "#49372d", "#5c4a3f", "#6e5a4d", "#85705f", "#a08473", "#bd9a86"),
                   "b": _r("#2a2726", "#383433", "#46403d", "#555050", "#67625e", "#7b7875", "#928c86"),
                   "g": None},
    # Consortium Foundry (concept_minigun_00, concept_steampunk_00): tan copper, black iron, oxblood wood
    "foundry_copper": {"p": _r("#5c2a20", "#6e372d", "#7b4231", "#85503a", "#8f6040", "#9b7146", "#b98550", "#f2ba72"),
                       "s": _r("#2e2722", "#44403d", "#504843", "#62554e", "#746d68", "#8d8680"),
                       "d": _r("#131110", "#1a1715", "#221e1b", "#2c2723", "#38322d"),
                       "m": _r("#201c18", "#2a2521", "#35302c", "#453c37", "#584c44", "#6c6058"),
                       "w": _r("#160a07", "#210e0a", "#2b130d", "#351b13", "#41231a", "#4e2c20", "#5e382a"),
                       "a": _r("#91683e", "#c28a53", "#fdcc7c"), "l": _r("#221f1d", "#332e2b", "#44403d", "#574f4a", "#6c645f", "#847d77", "#a09890"),
                       "b": _r("#1e1717", "#2a2122", "#352e30", "#453f43", "#565057", "#6a636a", "#7f787e"),
                       "g": None},
    "foundry_steam": {"p": _r("#3a2a22", "#4a3933", "#6a483a", "#8e6546", "#a87650", "#c08354"),
                      "s": _r("#19110f", "#221e1a", "#312520", "#36302b", "#4a4038"),
                      "d": _r("#120c0a", "#19110f", "#221e1a", "#312520"),
                      "m": _r("#221e1a", "#36302b", "#4e4640", "#6a625a"),
                      "w": _r("#2e150f", "#40201a", "#552c22", "#6a382a"),
                      "a": _r("#a87650", "#c08354", "#e8b070"), "g": None},
    # (concept_tomygun_00): blued gunmetal and dark walnut
    "foundry_blued": {"p": _r("#1a1716", "#24201d", "#2a2625", "#302a27", "#3a3430", "#49413b", "#5e534b"),
                      "s": _r("#201c19", "#2a2625", "#37312f", "#4b4440"),
                      "d": _r("#0f0e0d", "#161312", "#1e1b1a", "#272321", "#322c29", "#3f3835"),
                      "m": _r("#201c19", "#2e2a28", "#3e3835", "#504741", "#665a52"),
                      "w": _r("#19100d", "#251310", "#2b1910", "#311c13", "#372219", "#40281c", "#4a3023"),
                      "a": _r("#5e5048", "#8a7a6e", "#a89888"), "l": _r("#1e1a18", "#2a2523", "#38312d", "#4a4039", "#5c5048", "#71635a", "#88796f"),
                      "g": None},
    # Meridian Arms (concept_rifle_00, concept_rifle_01): service gunmetal, dark red wood, copper accents
    "meridian_service": {"p": _r("#1a1716", "#201c19", "#26211e", "#2e2724", "#35302d", "#443c37", "#584c45"),
                         "s": _r("#1a1716", "#24201d", "#2e2a28", "#3a3430"),
                         "d": _r("#100e0e", "#171413", "#1e1a18", "#262220", "#312c29"),
                         "m": _r("#24201d", "#332e2b", "#423b37", "#524a45", "#625953", "#766e69"),
                         "w": _r("#1b110d", "#251210", "#2a1711", "#301c16", "#372218", "#432a1d"), "b": _r("#2c2624", "#38312e", "#454140", "#555150", "#615e5d", "#6c6968", "#7a7776"),
                         "a": _r("#635f5d", "#7c7876", "#9a9692"), "l": _r("#100f0d", "#181513", "#1e1a18", "#292420", "#3a322d", "#4b3d34", "#5a4c42"),
                         "g": None},
    "meridian_copper": {"p": _r("#18110e", "#1f1c18", "#28211e", "#312824", "#4b3835", "#5e4844"),
                        "s": _r("#6a4530", "#8d6045", "#a87452", "#c08a62"),
                        "d": _r("#150a06", "#18110e", "#1f1c18", "#28211e"),
                        "m": _r("#1a1614", "#251e1c", "#312824", "#4b3835", "#625050"),
                        "w": _r("#150a06", "#28140f", "#34190f", "#42221a"),
                        "a": _r("#8d6045", "#c08a62", "#e0aa80"), "b": _r("#1e1717", "#2a2122", "#352e30", "#453f43", "#565057", "#6a636a", "#7f787e"),
                        "g": None},
    "meridian_polymer": {"p": _r("#141516", "#1c1d1f", "#242628", "#2e3033", "#3a3d40"),
                         "s": _r("#3a3a2e", "#4a4a3a", "#5a5a46", "#6c6c54"),
                         "d": _r("#0e0f10", "#141516", "#1c1d1f", "#242628"),
                         "m": _r("#242628", "#33363a", "#45494e", "#5c6166", "#787d82"),
                         "w": _r("#2a2a22", "#3a3a2e", "#4a4a3a", "#5a5a46"),
                         "a": _r("#5c6166", "#787d82", "#9aa0a6"), "g": None},
    "meridian_desert": {"p": _r("#5a4a34", "#6e5a40", "#82704e", "#968460", "#aa9872"),
                        "s": _r("#2a2620", "#36302a", "#443c34", "#544a40"),
                        "d": _r("#18160f", "#221e18", "#2c2720", "#36302a"),
                        "m": _r("#231f1c", "#312b28", "#453e39", "#5a5450", "#7a7672"),
                        "w": _r("#3e2a1a", "#4e3420", "#5e3e26", "#6e4a2e"),
                        "a": _r("#968460", "#b4a27e", "#d0c09a"), "g": None},
    # Prefecture Neonworks (concept_weapons_futuristic_00): khaki gold, pale steel, copper coils, a lit crystal
    "neon_khaki_violet": {"p": _r("#41382b", "#53422d", "#5d5036", "#716140", "#90774e", "#be9b64"),
                          "s": _r("#3a4248", "#505b63", "#6e7578", "#898d8b", "#a9b0b2", "#c0beb2"),
                          "d": _r("#191414", "#201b1a", "#262320", "#332e2a"),
                          "m": _r("#505b63", "#6e7578", "#898d8b", "#a9b0b2", "#c0beb2"),
                          "w": _r("#41382b", "#53422d", "#5d5036", "#716140"),
                          "a": _r("#8a4424", "#b85c30", "#d0703c", "#e88a4a", "#f4a868"), "g": "#9a5cff"},
    "neon_khaki_jade": {"p": _r("#41382b", "#53422d", "#5d5036", "#716140", "#90774e", "#be9b64"),
                        "s": _r("#3a4248", "#505b63", "#6e7578", "#898d8b", "#a9b0b2", "#c0beb2"),
                        "d": _r("#191414", "#201b1a", "#262320", "#332e2a"),
                        "m": _r("#505b63", "#6e7578", "#898d8b", "#a9b0b2", "#c0beb2"),
                        "w": _r("#41382b", "#53422d", "#5d5036", "#716140"),
                        "a": _r("#8a4424", "#b85c30", "#d0703c", "#e88a4a", "#f4a868"), "g": "#3ce05a"},
    "neon_white_cyan": {"p": _r("#7a7e80", "#94989a", "#aeb2b2", "#c6c8c4", "#dcdcd4"),
                        "s": _r("#262a30", "#30363c", "#3c444c", "#4a5560"),
                        "d": _r("#141618", "#1c1f22", "#24282c", "#2e3338"),
                        "m": _r("#3c444c", "#505b63", "#6e7578", "#898d8b"),
                        "w": _r("#3c444c", "#4a5560", "#5a6670"),
                        "a": _r("#8a4424", "#b85c30", "#d0703c", "#e88a4a"), "g": "#30e0f0"},
    "neon_black_pink": {"p": _r("#121214", "#1a1a1e", "#222228", "#2c2c34", "#383842"),
                        "s": _r("#3a4248", "#505b63", "#6e7578", "#898d8b"),
                        "d": _r("#0c0c0e", "#121214", "#1a1a1e", "#222228"),
                        "m": _r("#505b63", "#6e7578", "#898d8b", "#a9b0b2"),
                        "w": _r("#222228", "#2c2c34", "#383842"),
                        "a": _r("#8a4424", "#b85c30", "#d0703c", "#e88a4a"), "g": "#ff4ab4"},
    # Keeper Relicworks (concept_weapons_hiddencivil_00): old gold and pale steel, black magazines, a crest of horns
    "relic_gold_steel": {"p": _r("#463d2b", "#564b33", "#62573a", "#706643", "#867c55", "#a89d68", "#c8bc84"),
                         "s": _r("#444e56", "#525e66", "#606b70", "#768084", "#848888", "#a0a4a2", "#c3c2b7"),
                         "d": _r("#1a1514", "#1e1918", "#2f2a26", "#3c3630"),
                         "m": _r("#444e56", "#606b70", "#848888", "#a0a4a2", "#c3c2b7"),
                         "w": _r("#2f2a26", "#463d2b", "#564b33", "#62573a"),
                         "a": _r("#867c55", "#a89d68", "#d8c890", "#f0e4b0"), "g": "#7ad8e8"},
    "relic_teal_gold": {"p": _r("#0e3c46", "#14506a", "#1d5f73", "#2a7280", "#3a8a90"),
                        "s": _r("#463d2b", "#62573a", "#867c55", "#a89d68", "#c8bc84"),
                        "d": _r("#101618", "#182226", "#1e2a30", "#26343a"),
                        "m": _r("#606b70", "#848888", "#a0a4a2", "#c3c2b7"),
                        "w": _r("#2f2a26", "#463d2b", "#564b33"),
                        "a": _r("#a89d68", "#d8b048", "#f0d070"), "g": "#62e0c8"},
    "relic_ivory": {"p": _r("#8a8470", "#a09a84", "#b6b09a", "#cac4ae", "#dcd8c4"),
                    "s": _r("#463d2b", "#62573a", "#867c55", "#a89d68", "#c8bc84"),
                    "d": _r("#1e1918", "#2f2a26", "#3c3630", "#4a4440"),
                    "m": _r("#606b70", "#848888", "#a0a4a2", "#c3c2b7"),
                    "w": _r("#463d2b", "#564b33", "#62573a"),
                    "a": _r("#a89d68", "#d8b048", "#f0d070"), "g": "#7ad8e8"},
    # Hollow Bioforge (concept_pistol_alien_00, concept_railgun_alien_00, concept_sniper_alien_00)
    "hollow_crimson": {"p": _r("#1e0b0b", "#2a0a0a", "#361111", "#481919", "#5a2020", "#722929", "#8c3836"),
                       "s": _r("#131110", "#1c1918", "#262322", "#322e2c"),
                       "d": _r("#0e0c0b", "#161412", "#1e1b19", "#292624"),
                       "m": _r("#161412", "#292624", "#3a3634", "#4a4644"),
                       "w": _r("#1d0a0a", "#290c0b", "#3a1110"),
                       "a": _r("#3a2507", "#674312", "#8a5d20", "#ae7c37", "#d29c4c"), "c": _r("#0c2a0c", "#143c12", "#1e5219", "#2e6a26"),
                       "g": "#3a93ac"},
    "hollow_teal": {"p": _r("#080f13", "#0a1a1e", "#0d2528", "#123235", "#194243", "#2a5c5d"),
                    "s": _r("#39443c", "#4d5c52", "#616950", "#70755d", "#868a72", "#a6ac8c"),
                    "d": _r("#03100f", "#091419", "#0f1e22", "#152a2e"),
                    "m": _r("#121b20", "#223040", "#344658", "#45586a", "#5a6c7c"),
                    "w": _r("#0f2e31", "#1c3a40", "#2e444b"),
                    "a": _r("#1a7078", "#26949b", "#4ac0c8", "#7ae4ea"), "l": _r("#1f1c1b", "#2c2826", "#3a3532", "#4a423f", "#5c5452", "#70675f", "#857a72"),
                    "g": "#1d9ca4"},
    "hollow_magenta": {"p": _r("#21121a", "#2d1721", "#371d28", "#422030", "#4e2436", "#5f293f", "#743650"),
                       "s": _r("#131314", "#1b1a1a", "#242827", "#393e3c", "#4e5452"),
                       "d": _r("#101010", "#181717", "#211f20", "#2c2a2c", "#393638", "#484444"),
                       "m": _r("#171616", "#201e1e", "#2c2829", "#3a3335", "#48403f", "#5a5350"),
                       "w": _r("#2a151e", "#3b1e2a", "#532437"),
                       "a": _r("#5a3c10", "#8a6420", "#b08424", "#cc9a34", "#e4b650"), "b": _r("#0a201c", "#102f29", "#1c3c37", "#2a4e47", "#3a6b62", "#54857c", "#74a298"),
                       "g": "#48c8a0"},
    "hollow_bone": {"p": _r("#5e5648", "#76705e", "#8e8874", "#a8a28c", "#c0baa2"),
                    "s": _r("#1a201d", "#24302a", "#2e3c35", "#3a4a42"),
                    "d": _r("#0e1210", "#141a17", "#1a201d", "#24302a"),
                    "m": _r("#24302a", "#3a4a42", "#4f6b5b", "#6a8a76"),
                    "w": _r("#3a3428", "#4a4434", "#5e5648"),
                    "a": _r("#2a8a4a", "#3cc060", "#5dff8a"), "g": "#5dff8a"},
    # Hearthwood Gunsmiths - the old world's powder and steel (concept_blunderbust_00, concept_special_shotgun_00)
    "old_walnut_iron": {"p": _r("#16100d", "#241f1d", "#302926", "#37312f", "#47403e", "#68605c"),
                        "s": _r("#16100d", "#24140d", "#311e14", "#3e2618", "#4e301e"),
                        "d": _r("#0e0d0b", "#16100d", "#24140d", "#311e14"),
                        "m": _r("#1c1916", "#25211f", "#2e2b28", "#37312e", "#403a3a", "#4c4643", "#675e5b"),
                        "l": _r("#221c1b", "#2e2828", "#3c3634", "#4c4643", "#5a5350", "#69625f", "#807770"),
                        "w": _r("#170c07", "#22130c", "#28160e", "#2f1d14", "#372217", "#432b1c"),
                        "a": _r("#6a5a40", "#8a7650", "#a89060"), "g": None},
    "old_black_brass": {"p": _r("#0b0b0a", "#0f0e0d", "#161413", "#1c1a18", "#23201e", "#312a27", "#423c39"),
                        "s": _r("#1f110a", "#28160e", "#352116", "#46301e"),
                        "d": _r("#0c0b0a", "#100f0e", "#191715", "#201c1b"),
                        "m": _r("#171514", "#1f1c1b", "#2b2826", "#3a3533", "#4d4744", "#665e5b"),
                        "w": _r("#170d08", "#22130c", "#28160e", "#2f1d14", "#372217", "#442c1d"),
                        "a": _r("#3f2c13", "#6a4a1c", "#8a5f28", "#a87231", "#c48a50", "#ccaa6c", "#d8c084"), "c": _r("#2c1610", "#3a1c12", "#4a2415", "#5b2e1a", "#6b3721"), "g": None},
    "old_engraved_silver": {"p": _r("#4a4c50", "#5e6064", "#76787c", "#8e9094", "#a8aaae", "#c4c6c8"),
                            "s": _r("#24140d", "#311e14", "#3e2618", "#4e301e"),
                            "d": _r("#16100d", "#24140d", "#311e14"),
                            "m": _r("#5e6064", "#76787c", "#8e9094", "#a8aaae"),
                            "w": _r("#24140d", "#311e14", "#3e2618", "#4e301e", "#5e3a24"),
                            "a": _r("#a57842", "#c89a5a", "#e8c080"), "g": None},
    "old_pale_oak": {"p": _r("#2a2624", "#3a3532", "#4c4642", "#5e5854"),
                     "s": _r("#5a3e24", "#6e4c2e", "#82603c", "#96724a", "#aa8658"),
                     "d": _r("#1a1614", "#2a2624", "#3a3532"),
                     "m": _r("#3a3532", "#4c4642", "#5e5854", "#7a7470"),
                     "w": _r("#5a3e24", "#6e4c2e", "#82603c", "#96724a", "#aa8658"),
                     "a": _r("#8a7650", "#a89060", "#c8aa70"), "g": None},
    # Prototype (concept_experiment_00): teal instrument steel, a leather pack, a grid of red buttons
    "proto_teal": {"p": _r("#232828", "#2c3333", "#384444", "#445656", "#566969", "#6d8585", "#8fafaf"),
                   "s": _r("#1e0e0a", "#2b160e", "#351b13", "#3f2319", "#502d21", "#683d2b"),
                   "d": _r("#0f1010", "#151818", "#1c1d1d", "#232424", "#2c2e2e", "#373838"),
                   "m": _r("#1c1c1c", "#282828", "#343434", "#444444", "#585858", "#6e6e6e", "#8a8a8a"),
                   "w": _r("#31160f", "#42201a", "#53291c"), "l": _r("#3a322e", "#4c433a", "#64554c", "#705e55", "#8e796d", "#978273", "#a8968a"),
                   "a": _r("#2b0707", "#3a0a0a", "#4a0c0c", "#6a1919", "#861f1f", "#a83232"), "g": "#ff3a30",
                   "c": _r("#5c3a1a", "#7a5228", "#96683a", "#b08040", "#cfa058")},
    "proto_hazard": {"p": _r("#5a4a14", "#7a6418", "#9a7e1c", "#b89822", "#d4b030"),
                     "s": _r("#161616", "#1e1e1e", "#2a2a2a", "#363636"),
                     "d": _r("#101010", "#161616", "#1e1e1e"),
                     "m": _r("#2c2f2e", "#364141", "#4d5e5d", "#768886"),
                     "w": _r("#31160f", "#42201a", "#53291c"),
                     "a": _r("#801010", "#b01818", "#e02828", "#ff5050"), "g": "#7af0ff",
                     "c": _r("#6a3a20", "#8a4424", "#b85c30", "#d0703c", "#e88a4a")},
}

# --------------------------------------------------------------------------------------------- makers
# cultures: how much each people makes and carries this maker's weapons (sentient/world/lore.py CULT keys).
# arch: which archetypes they make (relative weights).  stat: multipliers on the archetype's rolls.  cpr: how hard
# their weapons are to work for someone who doesn't know them.  el: elements they favour.
FACTIONS = {
    "scrap": {
        "name": "Ashen Scrapworks", "short": "Scrapworks", "adj": "scrap",
        "cultures": {"ashen": 1.0, "iron": 0.12, "frost": 0.08, "hearth": 0.04, "meridian": 0.05},
        "arch": {"pistol": 1.0, "revolver": 0.45, "smg": 0.9, "rifle": 0.8, "shotgun": 1.0, "minigun": 0.22, "blunderbuss": 0.35,
                 "knife": 0.7, "machete": 1.0, "spear": 0.8, "club": 1.0, "axe": 0.6, "mace": 0.4, "whip": 0.35, "shockstick": 0.3},
        "pals": {"scrap_copper_plum": 1.5, "scrap_copper_iron": 0.8, "scrap_rust": 0.8, "scrap_molten": 0.22, "scrap_bare": 0.45},
        "stat": {"dmg": 1.12, "spr": 1.35, "jam": 0.03, "wt": 1.15, "rl": 1.1, "mag": 0.9, "val": 0.62, "dur": 0.7, "rec": 1.3},
        "cpr": 0.2, "tech": 0.45, "el": {"fire": 0.5, "toxin": 0.3, "shock": 0.2}, "el_p": 0.12,
        "pc": ["#ffb050", "#ff8a3a", "#ffd070"],
        "pats": {"plain": 1.0, "rust": 1.3, "molten": 0.25, "hazard": 0.4, "tape": 0.7},
        "pre": ["Rusty", "Jury-Rigged", "Scorched", "Salvaged", "Grim", "Gutter", "Bolted", "Rattletrap", "Feral", "Slag-Fed",
                "Bent", "Snarling"],
        "models": ["Gutterbite", "Rustjaw", "Slagspitter", "Bonecrank", "Shivbang", "Scrapsnarl", "Junkhowl", "Rivetmaw", "Pipehound"],
    },
    "foundry": {
        "name": "Consortium Foundry", "short": "Foundry", "adj": "foundry",
        "cultures": {"iron": 1.0, "meridian": 0.25, "hearth": 0.18, "stone": 0.3, "aurelian": 0.12, "frost": 0.1, "ashen": 0.15},
        "arch": {"pistol": 0.6, "revolver": 1.0, "smg": 1.0, "rifle": 0.7, "shotgun": 0.8, "minigun": 0.55, "sniper": 0.3,
                 "knife": 0.3, "club": 0.3, "mace": 0.3, "baton": 0.6, "shockstick": 1.0},
        "pals": {"foundry_copper": 1.0, "foundry_steam": 0.8, "foundry_blued": 0.9},
        "stat": {"dmg": 1.0, "spr": 1.0, "jam": 0.006, "wt": 1.2, "rl": 1.0, "mag": 1.25, "rof": 1.15, "val": 1.0, "dur": 1.3, "rec": 1.05},
        "cpr": 0.38, "tech": 0.5, "el": {"shock": 0.6, "fire": 0.4}, "el_p": 0.08,
        "pc": ["#ffe0a0", "#fff0c0"],
        "pats": {"plain": 1.0, "riveted": 1.0, "engraved": 0.3, "soot": 0.6},
        "pre": ["Steam-Fed", "Riveted", "Governor's", "Piston", "Boilerplate", "Chartered", "Brass-Bound", "Ledgered", "Furnace",
                "Clockwork", "Sooty"],
        "models": ["Boilermaker", "Governor No.9", "Piston-Chatter", "Ironmonger", "Charter-Gun", "Bellows", "Foreman", "Cogwright",
                   "Smokestack"],
    },
    "meridian": {
        "name": "Meridian Arms", "short": "Meridian", "adj": "service",
        "cultures": {"meridian": 1.0, "neo": 0.3, "iron": 0.3, "aurelian": 0.2, "hearth": 0.1, "sun": 0.1},
        "arch": {"pistol": 1.0, "revolver": 0.35, "smg": 0.8, "rifle": 1.0, "sniper": 0.6, "shotgun": 0.8, "knife": 0.6,
                 "baton": 1.0, "shockstick": 0.5, "machete": 0.3},
        "pals": {"meridian_service": 1.0, "meridian_copper": 0.6, "meridian_polymer": 0.9, "meridian_desert": 0.5},
        "stat": {"dmg": 1.0, "spr": 0.75, "jam": 0.002, "wt": 0.95, "rl": 0.9, "mag": 1.0, "val": 1.15, "dur": 1.2, "rec": 0.85},
        "cpr": 0.42, "tech": 0.72, "el": {"shock": 0.4, "fire": 0.3, "cryo": 0.3}, "el_p": 0.06,
        "pc": ["#fff4c8", "#ffe8a0"],
        "pats": {"plain": 1.2, "camo": 0.6, "two_tone": 0.7, "worn": 0.5},
        "pre": ["Tactical", "Precision", "Service", "Patrol", "Marksman's", "Federal", "Sentry", "Civic", "Standard-Issue",
                "Compact", "Reliable"],
        "models": ["M-21 Patrol", "Sentry .45", "Warden DMR", "Civic-9", "Bulwark", "Peacekeeper", "Courier", "Model 77", "Meridian SR"],
    },
    "neon": {
        "name": "Prefecture Neonworks", "short": "Neonworks", "adj": "neon",
        "cultures": {"neo": 1.0, "meridian": 0.2},
        "arch": {"pistol": 1.0, "smg": 0.9, "rifle": 0.8, "railgun": 0.35, "sniper": 0.35, "shotgun": 0.4, "plasma": 0.7,
                 "sword": 0.6, "knife": 0.4, "baton": 0.6, "shockstick": 0.5},
        "pals": {"neon_khaki_violet": 1.0, "neon_khaki_jade": 0.9, "neon_white_cyan": 0.6, "neon_black_pink": 0.5},
        "stat": {"dmg": 1.04, "spr": 0.8, "jam": 0.0, "wt": 0.9, "rl": 0.85, "mag": 1.1, "val": 1.4, "dur": 1.0, "rec": 0.7},
        "cpr": 0.58, "tech": 0.86, "el": {"shock": 0.5, "plasma": 0.6, "cryo": 0.3}, "el_p": 0.18, "energy": True,
        "pc": ["#b080ff", "#60ff90", "#60f0ff", "#ff70c8"],
        "pats": {"plain": 1.0, "circuit": 0.9, "two_tone": 0.6, "lacquer": 0.5},
        "pre": ["Holo", "Ion", "Lumen", "Arc", "Prism", "Kinetic", "Lantern", "Neon", "Quantum", "Kitsune", "Shiny"],
        "models": ["LX-7 Lumen", "Hikari", "Kitsune Mk.II", "Tanuki", "Raijin", "Hotaru", "Yatagarasu", "Neko-9", "Shiro"],
    },
    "relic": {
        "name": "Keeper Relicworks", "short": "Relicworks", "adj": "relic",
        "cultures": {"elder": 1.0},
        "arch": {"pistol": 0.9, "smg": 0.7, "rifle": 1.0, "shotgun": 0.6, "sniper": 0.5, "railgun": 0.25, "spear": 1.0, "sword": 1.0,
                 "knife": 0.4, "mace": 0.3},
        "pals": {"relic_gold_steel": 1.0, "relic_teal_gold": 0.6, "relic_ivory": 0.5},
        "stat": {"dmg": 1.1, "spr": 0.7, "jam": 0.0, "wt": 0.85, "rl": 0.9, "mag": 1.0, "val": 1.9, "dur": 2.0, "rec": 0.65},
        "cpr": 0.72, "tech": 0.9, "el": {"shock": 0.4, "neural": 0.3, "plasma": 0.3}, "el_p": 0.15, "energy": True,
        "pc": ["#9ae8f8", "#d8f8ff"],
        "pats": {"engraved": 1.3, "plain": 0.6, "glyph": 0.9},
        "pre": ["Ancestral", "Sealed", "Warden's", "Hallowed", "Lost-Age", "Gilded", "Tidebound", "Keeper's", "Oathbound", "Old-Light",
                "Sunken"],
        "models": ["Seal-Lance", "Oathkeeper", "Tide-of-Ages", "Lantern of Keth", "Vault-Song", "Covenant", "Archive", "Heron",
                   "Second Dawn"],
    },
    "hollow": {
        "name": "Hollow Bioforge", "short": "Bioforge", "adj": "alien",
        "cultures": {},
        "arch": {"raygun": 1.0, "railgun": 0.6, "sniper": 0.6, "plasma": 0.5, "whip": 0.4, "shockstick": 0.3, "spear": 0.3},
        "pals": {"hollow_crimson": 1.0, "hollow_teal": 0.8, "hollow_magenta": 0.7, "hollow_bone": 0.5},
        "stat": {"dmg": 1.18, "spr": 0.65, "jam": 0.0, "wt": 0.8, "rl": 1.0, "mag": 1.0, "val": 2.6, "dur": 1.6, "rec": 0.5},
        "cpr": 0.93, "tech": 1.0, "el": {"neural": 0.6, "shock": 0.5, "plasma": 0.4}, "el_p": 0.35, "energy": True,
        "pc": ["#5ae0ff", "#f0c040", "#5dff8a", "#ff5a8a"],
        "pats": {"veins": 1.0, "chitin": 1.0, "plain": 0.4},
        "pre": ["Chitinous", "Choir-Tuned", "Pulsing", "Vein-Lit", "Hive-Grown", "Whispering", "Humming", "Sleepless", "Hushed",
                "Moulted"],
        "models": ["Choir-Spike", "Vein Lance", "Whisper-Coil", "Thrum", "Hive-Sting", "Glasslung", "Murmur", "Ninefold", "Quiet Eye"],
    },
    "oldworld": {
        "name": "Hearthwood Gunsmiths", "short": "Hearthwood", "adj": "old",
        "cultures": {"hearth": 1.0, "frost": 1.0, "sun": 0.9, "aurelian": 1.0, "verdant": 0.7, "stone": 0.8, "iron": 0.25},
        "arch": {"pistol": 0.6, "revolver": 0.8, "rifle": 0.7, "shotgun": 0.9, "blunderbuss": 0.8, "sniper": 0.25, "knife": 1.0,
                 "sword": 1.0, "machete": 0.4, "axe": 0.9, "spear": 0.9, "club": 0.8, "mace": 0.7, "whip": 0.6, "baton": 0.2},
        "pals": {"old_walnut_iron": 1.0, "old_black_brass": 0.8, "old_engraved_silver": 0.4, "old_pale_oak": 0.6},
        "stat": {"dmg": 1.0, "spr": 1.15, "jam": 0.012, "wt": 1.1, "rl": 1.35, "mag": 0.6, "rof": 0.7, "val": 0.85, "dur": 1.1, "rec": 1.15},
        "cpr": 0.26, "tech": 0.2, "el": {"fire": 0.6}, "el_p": 0.03,
        "pc": ["#fff0d0", "#ffe0b0"],
        "pats": {"plain": 1.0, "engraved": 0.6, "grain": 1.0, "worn": 0.6},
        "pre": ["Heirloom", "Frontier", "Hunter's", "Old", "Engraved", "Yeoman's", "Trusty", "Widow's", "Long", "Black-Powder",
                "Grandsire's"],
        "models": ["Brown Bess", "Widowmaker", "Thunderer", "Long Tom", "Hedge-Pistol", "Yeoman", "Old Faithful", "Rook", "Bramble"],
    },
    "proto": {
        "name": "Lattice Prototype Works", "short": "Prototype", "adj": "prototype",
        "cultures": {"meridian": 0.05, "neo": 0.05, "iron": 0.04},
        "arch": {"projector": 1.0, "railgun": 0.4, "shockstick": 0.4, "plasma": 0.4},
        "pals": {"proto_teal": 1.0, "proto_hazard": 0.6},
        "stat": {"dmg": 1.2, "spr": 0.9, "jam": 0.02, "wt": 1.35, "rl": 1.2, "mag": 1.0, "val": 2.4, "dur": 0.8, "rec": 0.8},
        "cpr": 0.97, "tech": 0.95, "el": {"shock": 0.5, "cryo": 0.5, "fire": 0.4}, "el_p": 0.6, "energy": True,
        "pc": ["#7af0ff", "#ff5a30", "#c8f0ff"],
        "pats": {"plain": 1.0, "hazard": 0.8, "lab": 0.8},
        "pre": ["Unstable", "Prototype", "Classified", "Volatile", "Experimental", "Uncertified", "Recalled", "Beta"],
        "models": ["Proto-Arc XR", "Unit 0", "Lattice Projector", "Mk.0 Tempest", "Project Hush", "Test Article 7", "Sundial"],
    },
}

# culture -> makers in its own towns (weights) - used by shops, distribution and loot
def culture_makers(culture):
    out = {}
    for fk, F in FACTIONS.items():
        w = F["cultures"].get(culture, 0.0)
        if w > 0:
            out[fk] = w
    return out or {"oldworld": 1.0}


# --------------------------------------------------------------------------------------------- archetypes
# kind: gun | energy | melee.  hand: how it is held (one-handed pistol grip; rifle shouldered; heavy at the hip; melee1 one
# hand; melee2 both; polearm; whip; prod).  len: its length in model texels (the browser's unit: web/js/weapons).
ARCH = {
    "pistol": dict(key="wpn_pistol", noun="Pistol", kind="gun", hand="pistol", skill="firearm", dmg=(11, 17), dt="bullet_lo",
                   rof=(2.6, 4.0), auto=0.06, mag=(7, 15), rl=(1.3, 1.8), spr=(2.0, 3.2), rng=(32, 48), rec=(2.4, 4.0), wt=(0.8, 1.25),
                   noise=0.9, ammo="pistol", dur=900, val=70, tech=0.42, len=(30, 38), nouns=["Pistol", "Sidearm", "Handgun", "Pistol"]),
    "revolver": dict(key="wpn_revolver", noun="Revolver", kind="gun", hand="pistol", skill="firearm", dmg=(16, 25), dt="bullet_lo",
                     rof=(1.5, 2.4), auto=0.0, mag=(5, 6), rl=(2.2, 3.0), spr=(1.8, 2.8), rng=(36, 52), rec=(4.0, 6.5), wt=(1.0, 1.5),
                     noise=1.0, ammo="pistol", dur=1400, val=95, tech=0.4, len=(32, 42), nouns=["Revolver", "Six-Gun", "Wheelgun"]),
    "smg": dict(key="wpn_smg", noun="SMG", kind="gun", hand="pistol2", skill="firearm", dmg=(8, 12), dt="bullet_lo", rof=(8.0, 12.0),
                auto=1.0, mag=(20, 40), rl=(1.8, 2.4), spr=(3.5, 5.0), rng=(24, 36), rec=(1.4, 2.2), wt=(2.2, 3.6), noise=0.95,
                ammo="pistol", dur=1600, val=150, tech=0.55, len=(44, 62), nouns=["SMG", "Chatterer", "Machine Pistol", "Trench Broom"]),
    "rifle": dict(key="wpn_rifle", noun="Rifle", kind="gun", hand="rifle", skill="firearm", dmg=(20, 30), dt="bullet_hi", rof=(4.0, 7.5),
                  auto=0.65, mag=(15, 30), rl=(2.0, 2.6), spr=(1.0, 1.8), rng=(70, 110), rec=(2.6, 4.2), wt=(3.2, 4.6), noise=1.1,
                  ammo="rifle", dur=2200, val=230, tech=0.58, len=(82, 100), nouns=["Rifle", "Carbine", "Battle Rifle", "Repeater"]),
    "sniper": dict(key="wpn_sniper", noun="Sniper", kind="gun", hand="rifle", skill="firearm", dmg=(52, 80), dt="bullet_hi",
                   rof=(0.6, 0.95), auto=0.0, mag=(4, 8), rl=(2.6, 3.4), spr=(0.12, 0.3), rng=(140, 200), rec=(7.0, 10.0), wt=(5.0, 7.5),
                   noise=1.25, ammo="heavy", dur=1500, val=380, tech=0.62, len=(100, 122), nouns=["Sniper", "Longshot", "Marksman Rifle"]),
    "shotgun": dict(key="wpn_shotgun", noun="Shotgun", kind="gun", hand="rifle", skill="firearm", dmg=(6, 9), dt="pellet", pel=(7, 10),
                    rof=(1.0, 1.6), auto=0.08, mag=(2, 8), rl=(2.6, 3.6), spr=(5.5, 8.0), rng=(18, 26), rec=(6.0, 9.0), wt=(3.0, 4.2),
                    noise=1.2, ammo="shell", dur=1400, val=170, tech=0.45, len=(78, 96), nouns=["Shotgun", "Scattergun", "Trench Sweeper"]),
    "blunderbuss": dict(key="wpn_blunderbuss", noun="Blunderbuss", kind="gun", hand="rifle", skill="firearm", dmg=(5, 8), dt="pellet",
                        pel=(10, 14), rof=(0.3, 0.45), auto=0.0, mag=(1, 1), rl=(4.0, 5.5), spr=(9.0, 12.0), rng=(10, 16), rec=(8, 12),
                        wt=(3.6, 4.8), noise=1.3, ammo="shot", dur=900, val=90, tech=0.16, len=(70, 84), smoke=True,
                        nouns=["Blunderbuss", "Thunderer", "Coach Gun"]),
    "minigun": dict(key="wpn_minigun", noun="Minigun", kind="gun", hand="heavy", skill="firearm", dmg=(9, 13), dt="bullet_hi",
                    rof=(14.0, 20.0), auto=1.0, mag=(100, 200), rl=(4.5, 6.0), spr=(3.5, 5.0), rng=(50, 70), rec=(1.0, 1.6), wt=(11, 16),
                    noise=1.3, ammo="rifle", dur=4000, val=620, tech=0.68, len=(64, 78), chg=(0.6, 0.9),
                    nouns=["Minigun", "Shredder", "Rotary Cannon", "Grinder"]),
    "railgun": dict(key="wpn_railgun", noun="Railgun", kind="energy", hand="rifle", skill="energy", dmg=(70, 110), dt="kinetic",
                    rof=(0.4, 0.6), auto=0.0, mag=(3, 6), rl=(3.0, 3.8), spr=(0.05, 0.15), rng=(180, 240), rec=(6.0, 9.0), wt=(6.0, 9.0),
                    noise=1.0, ammo="rail", dur=1200, val=900, tech=0.9, len=(96, 118), chg=(0.7, 1.1), nouns=["Railgun", "Lance", "Coilgun"]),
    "raygun": dict(key="wpn_raygun", noun="Raygun", kind="energy", hand="pistol", skill="energy", dmg=(13, 20), dt="plasma",
                   rof=(2.4, 3.6), auto=0.1, mag=(12, 24), rl=(1.4, 1.9), spr=(0.8, 1.6), rng=(40, 60), rec=(0.8, 1.6), wt=(0.9, 1.4),
                   noise=0.5, ammo="cell", dur=1400, val=420, tech=0.95, len=(34, 44), nouns=["Raygun", "Emitter", "Blaster", "Sting"]),
    "plasma": dict(key="wpn_plasma", noun="Plasma Rifle", kind="energy", hand="rifle", skill="energy", dmg=(18, 26), dt="plasma",
                   rof=(4.0, 6.0), auto=0.8, mag=(24, 40), rl=(2.2, 2.8), spr=(1.2, 2.0), rng=(60, 90), rec=(1.0, 1.8), wt=(3.4, 4.6),
                   noise=0.7, ammo="cell", dur=1800, val=560, tech=0.9, len=(78, 96), nouns=["Plasma Rifle", "Ion Repeater", "Burner"]),
    "projector": dict(key="wpn_projector", noun="Projector", kind="energy", hand="heavy", skill="energy", dmg=(5, 8), dt="shock",
                      rof=(8.0, 10.0), auto=1.0, mag=(60, 90), rl=(3.4, 4.2), spr=(0.6, 1.0), rng=(14, 22), rec=(0.3, 0.6),
                      wt=(7.0, 9.5), noise=0.6, ammo="cell", dur=900, val=1100, tech=0.95, len=(44, 54), beam=True,
                      nouns=["Projector", "Arc Caster", "Field Emitter", "Lattice"]),
    # ---- melee (and the prod and the lash)
    "knife": dict(key="wpn_knife", noun="Knife", kind="melee", hand="melee1", skill="knife", dmg=(6, 9), dt="pierce", spd=(1.5, 1.9),
                  reach=(2.0, 2.3), wt=(0.25, 0.5), noise=0.1, dur=700, val=18, tech=0.05, len=(20, 28), nouns=["Knife", "Dagger", "Shank", "Dirk"]),
    "sword": dict(key="wpn_sword", noun="Sword", kind="melee", hand="melee1", skill="melee", dmg=(10, 15), dt="cut", spd=(1.0, 1.25),
                  reach=(2.7, 3.1), wt=(1.1, 1.7), noise=0.2, dur=1200, val=60, tech=0.1, len=(60, 78), nouns=["Sword", "Blade", "Sabre", "Katana"]),
    "machete": dict(key="wpn_machete", noun="Machete", kind="melee", hand="melee1", skill="melee", dmg=(9, 13), dt="cut", spd=(1.1, 1.35),
                    reach=(2.5, 2.8), wt=(0.7, 1.1), noise=0.15, dur=900, val=30, tech=0.1, len=(44, 56), nouns=["Machete", "Cleaver", "Hacker"]),
    "axe": dict(key="wpn_axe", noun="Axe", kind="melee", hand="melee2", skill="melee", dmg=(12, 17), dt="chop", spd=(0.75, 0.95),
                reach=(2.6, 2.9), wt=(1.6, 2.4), noise=0.2, dur=1100, val=40, tech=0.05, len=(48, 60), nouns=["Axe", "Hatchet", "War Axe"]),
    "spear": dict(key="wpn_spear", noun="Spear", kind="melee", hand="polearm", skill="melee", dmg=(10, 14), dt="pierce", spd=(0.85, 1.05),
                  reach=(3.4, 3.9), wt=(1.6, 2.4), noise=0.15, dur=1000, val=35, tech=0.03, len=(110, 132), nouns=["Spear", "Pike", "Lance", "Glaive"]),
    "club": dict(key="wpn_club", noun="Club", kind="melee", hand="melee1", skill="melee", dmg=(6, 10), dt="blunt", spd=(1.05, 1.3),
                 reach=(2.4, 2.7), wt=(0.8, 1.4), noise=0.2, dur=800, val=8, tech=0.0, len=(40, 52), nouns=["Club", "Bat", "Cudgel", "Pipe", "Plank"]),
    "mace": dict(key="wpn_mace", noun="Mace", kind="melee", hand="melee1", skill="melee", dmg=(11, 16), dt="blunt", spd=(0.8, 1.0),
                 reach=(2.5, 2.8), wt=(1.8, 2.6), noise=0.25, dur=1400, val=50, tech=0.05, len=(44, 54), nouns=["Mace", "Hammer", "Morning Star"]),
    "baton": dict(key="wpn_baton", noun="Baton", kind="melee", hand="melee1", skill="melee", dmg=(4, 7), dt="blunt", spd=(1.4, 1.7),
                  reach=(2.3, 2.6), wt=(0.5, 0.8), noise=0.15, dur=1500, val=25, tech=0.3, len=(36, 44), nouns=["Baton", "Truncheon", "Nightstick"]),
    "whip": dict(key="wpn_whip", noun="Whip", kind="melee", hand="whip", skill="melee", dmg=(3, 5), dt="whip", spd=(0.9, 1.15),
                 reach=(3.6, 4.4), wt=(0.4, 0.8), noise=0.55, dur=900, val=22, tech=0.0, len=(26, 32), nouns=["Whip", "Lash", "Bullwhip", "Quirt"]),
    "shockstick": dict(key="wpn_shockstick", noun="Shock Stick", kind="melee", hand="prod", skill="melee", dmg=(1.5, 3.0), dt="shock",
                       spd=(1.2, 1.5), reach=(2.4, 2.7), wt=(0.9, 1.3), noise=0.45, ammo="battery", mag=(18, 30), rl=(1.8, 2.4),
                       shk=(0.45, 0.65), dur=1600, val=55, tech=0.5, len=(64, 76), nouns=["Shock Stick", "Prod", "Stun Baton", "Goad"]),
}
MELEE = {k for k, a in ARCH.items() if a["kind"] == "melee"}
RANGED = {k for k, a in ARCH.items() if a["kind"] != "melee"}
BASE_KEYS = {a["key"]: k for k, a in ARCH.items()}

AMMO = {"pistol": "ammo_pistol", "rifle": "ammo_rifle", "heavy": "ammo_heavy", "shell": "shell", "scrap": "ammo_scrap", "shot": "lead_shot",
        "cartridge": "cartridge", "cell": "cell_energy", "lumen": "lumen_cell", "rail": "rail_slug", "battery": "battery_pack"}
# how many shots one item of ammunition is worth: a round, a shell, a slug is one; an energy cell is several (a beam only sips
# at it: three times as many); a battery pack charges a prod to the full, whatever it holds (0)
PER_ITEM = {"cell_energy": 10, "lumen_cell": 8, "battery_pack": 0}

# --------------------------------------------------------------------------------------------- rarity, elements, traits
RARITY = ["common", "uncommon", "rare", "epic", "legendary"]
RARITY_COL = ["#d8d8d8", "#5ad060", "#4a90ff", "#b05cff", "#ff9a20"]
RARITY_W = [55, 27, 12, 5, 1]
RARITY_DMG = [1.0, 1.08, 1.17, 1.28, 1.42]
RARITY_VAL = [1.0, 1.6, 2.6, 4.4, 8.0]
RARITY_TRAITS = [(0, 0), (1, 1), (1, 2), (2, 2), (2, 3)]

ELEMENTS = {
    # dt of the element's extra harm, its colour (projectile/glow tint), what it does in words
    "fire": {"dt": "burn", "col": "#ff7a2a", "word": "incendiary", "name": "Incendiary"},
    "shock": {"dt": "shock", "col": "#7ad0ff", "word": "shock", "name": "Galvanic"},
    "cryo": {"dt": "cryo", "col": "#a8e8ff", "word": "cryo", "name": "Frostbitten"},
    "toxin": {"dt": "toxin", "col": "#9adf3a", "word": "corrosive", "name": "Corrosive"},
    "neural": {"dt": "neural", "col": "#5dff8a", "word": "neural", "name": "Neural"},
    "plasma": {"dt": "plasma", "col": "#ff60d0", "word": "plasma", "name": "Plasma-Wreathed"},
}

TRAITS = {
    "hollowpoint": dict(name="Hollowpoint", kinds={"gun"}, dmg=1.1, pen=-0.25, bleed=1.35,
                        desc="rounds that open in the wound: more bleeding, less penetration"),
    "ap": dict(name="Armour-Piercing", kinds={"gun", "energy"}, pen=0.35, desc="punches through armour"),
    "quickdraw": dict(name="Quickdraw", kinds={"gun", "energy"}, rl=0.78, desc="fast to reload"),
    "extended": dict(name="Extended", kinds={"gun", "energy"}, mag=1.5, rl=1.08, desc="a larger magazine"),
    "precise": dict(name="Precise", kinds={"gun", "energy"}, spr=0.6, desc="tight grouping"),
    "rapid": dict(name="Rapid", kinds={"gun", "energy"}, rof=1.25, rec=1.1, desc="a faster action"),
    "heavy": dict(name="Heavy", kinds={"gun", "energy", "melee"}, dmg=1.2, rec=1.3, wt=1.22, spd=0.88, desc="hits harder, kicks harder"),
    "light": dict(name="Featherweight", kinds={"gun", "energy", "melee"}, wt=0.68, spd=1.12, desc="light in the hand"),
    "silent": dict(name="Silenced", kinds={"gun"}, noise=0.35, rng=0.93, desc="a suppressed report"),
    "rugged": dict(name="Rugged", kinds={"gun", "energy", "melee"}, dur=1.8, jam=0.25, desc="built to last"),
    "volatile": dict(name="Volatile", kinds={"gun", "energy"}, dmg=1.16, jam=2.2, desc="powerful and unpredictable"),
    "bloodletter": dict(name="Bloodletter", kinds={"gun", "melee"}, bleed=1.65, desc="wounds that will not close"),
    "merciful": dict(name="Merciful", kinds={"gun", "energy", "melee"}, dmg=0.55, stun=0.6, desc="made to bring someone down, not kill"),
    "twin": dict(name="Twin-Shot", kinds={"gun", "energy"}, pel_x=2, dmg=0.62, desc="two projectiles a shot"),
    "overcharge": dict(name="Overcharged", kinds={"energy"}, dmg=1.3, rl=1.15, desc="the cells run hot"),
    "chain": dict(name="Chain-Arc", kinds={"energy", "melee"}, arc=1, desc="the discharge jumps to someone near"),
    "keen": dict(name="Keen", kinds={"melee"}, dmg=1.15, bleed=1.3, desc="a wicked edge"),
    "brutal": dict(name="Brutal", kinds={"melee"}, dmg=1.25, spd=0.85, desc="made to break bones"),
    "longreach": dict(name="Long", kinds={"melee"}, reach=1.12, desc="longer than most"),
}

# what each maker calls its own: the word is also what the model is built as (web/js/weapons/blades.js: a Plank is a plank with
# nails in it, a Katana has the Neonworks' long blade, a Stun Baton is held straight through the fist)
MAKER_NOUNS = {
    ("oldworld", "pistol"): ["Flintlock", "Duelling Pistol", "Pistol"], ("oldworld", "shotgun"): ["Shotgun", "Double Gun", "Scattergun"],
    ("scrap", "knife"): ["Shank", "Shank", "Knife"], ("foundry", "knife"): ["Trench Knife", "Knife"], ("meridian", "knife"): ["Knife", "Combat Knife", "Dagger"],
    ("neon", "knife"): ["Knife", "Dirk"], ("relic", "knife"): ["Dagger", "Dirk"], ("oldworld", "knife"): ["Knife", "Hunting Knife", "Dagger", "Dirk"],
    ("neon", "sword"): ["Katana", "Katana", "Blade"], ("relic", "sword"): ["Sword", "Blade"],
    ("oldworld", "sword"): ["Sword", "Longsword", "Sabre", "Cutlass", "Blade"],
    ("meridian", "machete"): ["Machete"],
    ("scrap", "spear"): ["Spear", "Pike"], ("relic", "spear"): ["Spear", "Lance"], ("hollow", "spear"): ["Spear", "Lance"],
    ("scrap", "club"): ["Pipe", "Bat", "Plank", "Club", "Rebar"], ("foundry", "club"): ["Cudgel", "Pipe", "Club"],
    ("oldworld", "club"): ["Club", "Bat", "Cudgel"],
    ("foundry", "baton"): ["Truncheon", "Baton"], ("meridian", "baton"): ["Baton", "Baton", "Nightstick"], ("neon", "baton"): ["Baton"],
    ("oldworld", "baton"): ["Truncheon", "Baton"],
    ("scrap", "whip"): ["Lash", "Whip"], ("hollow", "whip"): ["Lash", "Whip"],
    ("foundry", "shockstick"): ["Shock Stick", "Prod", "Goad"], ("scrap", "shockstick"): ["Prod", "Goad", "Shock Stick"],
    ("meridian", "shockstick"): ["Stun Baton", "Stun Baton", "Shock Stick"], ("neon", "shockstick"): ["Stun Baton", "Shock Stick", "Prod"],
    ("hollow", "shockstick"): ["Goad", "Prod"], ("proto", "shockstick"): ["Prod", "Shock Stick"],
}

# --------------------------------------------------------------------------------------------- legendaries
LEGENDARY = {
    ("oldworld", "blunderbuss"): ("Grandmother's Thunder", "She kept it over the hearth for forty years and only took it down twice."),
    ("scrap", "shotgun"): ("The Rust Messiah", "It has saved more raiders than any prophet. It has buried more, too."),
    ("foundry", "minigun"): ("The Ninth Furnace", "Rated for a hundred thousand rounds and one very bad afternoon."),
    ("meridian", "pistol"): ("The Ledger", "Every round accounted for."),
    ("neon", "smg"): ("Lantern Fox", "It laughs in violet."),
    ("relic", "sniper"): ("Widow's Kiss", "The Keepers say it remembers every face it has seen through its lens."),
    ("hollow", "raygun"): ("The Choir's Whisper", "Those it strikes hear singing for days."),
    ("proto", "projector"): ("Lattice Unit 0", "DO NOT AIM AT PERSONNEL. (It was aimed at personnel.)"),
    ("foundry", "shockstick"): ("Old Sparky", "The stockyard foreman's prod. The cattle learned. So did the men."),
    ("relic", "sword"): ("The Last Keeper's Edge", "Forged before the Sealing; still sharp."),
    ("hollow", "railgun"): ("Ninefold Silence", "It does not fire so much as decide."),
    ("scrap", "machete"): ("Hungry Jenny", "Named for the warlord's daughter. She took it back eventually."),
    ("meridian", "rifle"): ("Peacekeeper Prime", "Issued to the Republic's first patrol. Never returned."),
    ("neon", "railgun"): ("Raijin's Spite", "The thunder god's own grudge, in a khaki shell."),
}

# --------------------------------------------------------------------------------------------- parts
# Part pools per archetype family (gun / energy / melee) and maker biases.  Each part may change stats (PART_STAT).
PARTS = {
    "bar": ["short", "std", "long", "heavy", "finned", "vented", "coil", "twin", "pipe", "shroud"],
    "mz": ["none", "brake", "flash", "suppressor", "flare", "comp", "coil_tip", "crystal", "prong"],
    "mag": ["box", "long", "curved", "drum", "pan", "tube", "cell", "canister", "belt", "none", "cylinder"],
    "stk": ["none", "wire", "wood", "skeletal", "padded", "heavy", "fold", "chitin"],
    "sgt": ["none", "iron", "dot", "scope", "holo", "crystal", "eye"],
    "grp": ["std", "angled", "wood", "wrapped", "bone", "chitin"],
    "und": ["none", "foregrip", "bayonet", "light", "bipod", "canister", "blade", "rail"],
}
PART_STAT = {
    ("bar", "short"): {"rng": 0.8, "spr": 1.15, "wt": 0.9, "ads": 1.1},
    ("bar", "long"): {"rng": 1.22, "spr": 0.82, "wt": 1.12, "ads": 0.85},
    ("bar", "heavy"): {"dmg": 1.08, "rec": 0.85, "wt": 1.15},
    ("bar", "finned"): {"rof": 1.08, "wt": 1.05},
    ("bar", "vented"): {"rec": 0.9},
    ("bar", "coil"): {"dmg": 1.06, "rng": 1.08},
    ("bar", "twin"): {"pel_x": 2, "dmg": 0.62, "spr": 1.2},
    ("bar", "pipe"): {"spr": 1.2, "dmg": 1.05},
    ("bar", "shroud"): {"noise": 0.8, "rec": 0.92},
    ("mz", "brake"): {"rec": 0.78, "noise": 1.08},
    ("mz", "flash"): {"spr": 0.95},
    ("mz", "suppressor"): {"noise": 0.35, "rng": 0.95, "spr": 0.95},
    ("mz", "flare"): {"spr": 1.25},
    ("mz", "comp"): {"rec": 0.8, "spr": 0.92},
    ("mz", "coil_tip"): {"dmg": 1.05},
    ("mz", "crystal"): {"spr": 0.85, "dmg": 1.04},
    ("mag", "long"): {"mag": 1.35, "rl": 1.08},
    ("mag", "curved"): {"mag": 1.2},
    ("mag", "drum"): {"mag": 2.1, "rl": 1.45, "wt": 1.15},
    ("mag", "pan"): {"mag": 1.8, "rl": 1.35, "wt": 1.1},
    ("mag", "belt"): {"mag": 2.5, "rl": 1.6, "wt": 1.2},
    ("mag", "tube"): {"rl": 1.25},
    ("mag", "canister"): {"mag": 1.4, "rl": 1.2},
    ("stk", "none"): {"rec": 1.3, "spr": 1.12, "wt": 0.85},
    ("stk", "wire"): {"rec": 1.1, "wt": 0.92},
    ("stk", "padded"): {"rec": 0.82},
    ("stk", "heavy"): {"rec": 0.75, "wt": 1.15},
    ("stk", "skeletal"): {"wt": 0.9},
    ("sgt", "scope"): {"ads": 0.4, "zoom": 3.0},
    ("sgt", "dot"): {"ads": 0.7, "zoom": 1.3},
    ("sgt", "holo"): {"ads": 0.65, "zoom": 1.4},
    ("sgt", "crystal"): {"ads": 0.55, "zoom": 2.0},
    ("sgt", "eye"): {"ads": 0.5, "zoom": 2.2},
    ("und", "foregrip"): {"rec": 0.85},
    ("und", "bipod"): {"spr": 0.9},
    ("und", "bayonet"): {"bash": 1.0},
    ("und", "blade"): {"bash": 1.2},
}
# which parts an archetype can take (others are fixed by the archetype or meaningless for it)
ARCH_PARTS = {
    "pistol": {"bar": ["short", "std", "long", "heavy", "vented", "pipe", "coil"], "mz": ["none", "none", "brake", "suppressor", "comp", "flash"],
               "mag": ["box", "box", "long"], "stk": ["none"], "sgt": ["iron", "iron", "dot", "holo"], "grp": ["std", "angled", "wood", "wrapped"],
               "und": ["none", "none", "light", "rail"]},
    "revolver": {"bar": ["short", "std", "long", "heavy", "vented"], "mz": ["none", "none", "brake", "comp"], "mag": ["cylinder"],
                 "stk": ["none"], "sgt": ["iron", "iron", "dot", "scope"], "grp": ["wood", "std", "wrapped", "bone"], "und": ["none"]},
    "smg": {"bar": ["short", "std", "finned", "vented", "shroud", "pipe"], "mz": ["none", "comp", "brake", "suppressor", "flash"],
            "mag": ["box", "long", "curved", "drum", "pan"], "stk": ["none", "wire", "wood", "fold", "skeletal"],
            "sgt": ["iron", "dot", "holo"], "grp": ["std", "angled", "wood", "wrapped"], "und": ["none", "foregrip", "light"]},
    "rifle": {"bar": ["std", "long", "heavy", "finned", "vented", "shroud", "pipe"], "mz": ["none", "brake", "flash", "suppressor", "comp"],
              "mag": ["box", "curved", "long", "drum", "pan"], "stk": ["wood", "skeletal", "padded", "heavy", "fold", "wire"],
              "sgt": ["iron", "dot", "scope", "holo"], "grp": ["std", "angled", "wood", "wrapped"],
              "und": ["none", "foregrip", "bayonet", "light", "bipod", "rail"]},
    "sniper": {"bar": ["long", "long", "heavy", "finned", "vented"], "mz": ["brake", "suppressor", "flash", "none"],
               "mag": ["box", "long"], "stk": ["wood", "padded", "heavy", "skeletal"], "sgt": ["scope", "scope", "crystal"],
               "grp": ["std", "wood", "angled"], "und": ["none", "bipod", "bipod", "blade"]},
    "shotgun": {"bar": ["short", "std", "long", "twin", "heavy", "finned", "pipe"], "mz": ["none", "none", "brake", "flare", "comp"],
                "mag": ["tube", "tube", "box", "drum", "none"], "stk": ["wood", "wood", "padded", "wire", "fold", "none"],
                "sgt": ["iron", "iron", "dot"], "grp": ["wood", "std", "wrapped"], "und": ["none", "foregrip", "light", "bayonet"]},
    "blunderbuss": {"bar": ["std", "long"], "mz": ["flare"], "mag": ["none"], "stk": ["wood"], "sgt": ["none", "iron"], "grp": ["wood"],
                    "und": ["none", "none", "bayonet"]},
    "minigun": {"bar": ["std", "long", "heavy"], "mz": ["none", "flash", "comp"], "mag": ["belt", "drum", "canister"], "stk": ["none"],
                "sgt": ["none", "iron"], "grp": ["std", "wrapped"], "und": ["none", "canister"]},
    "railgun": {"bar": ["coil", "long", "vented", "twin"], "mz": ["coil_tip", "crystal", "none"], "mag": ["cell", "canister"],
                "stk": ["skeletal", "padded", "chitin", "none"], "sgt": ["scope", "crystal", "holo", "eye"], "grp": ["std", "angled", "chitin"],
                "und": ["none", "canister", "rail"]},
    "raygun": {"bar": ["coil", "short", "std", "vented"], "mz": ["coil_tip", "crystal", "prong", "none"], "mag": ["cell", "canister", "none"],
               "stk": ["none"], "sgt": ["none", "crystal", "eye", "holo"], "grp": ["std", "angled", "chitin", "bone"], "und": ["none", "rail"]},
    "plasma": {"bar": ["coil", "vented", "std", "long"], "mz": ["coil_tip", "crystal", "none"], "mag": ["cell", "canister"],
               "stk": ["skeletal", "padded", "none", "chitin"], "sgt": ["holo", "crystal", "dot", "eye"], "grp": ["std", "angled", "chitin"],
               "und": ["none", "foregrip", "canister"]},
    "projector": {"bar": ["coil", "short", "vented"], "mz": ["coil_tip", "crystal", "prong"], "mag": ["canister", "cell"], "stk": ["none"],
                  "sgt": ["none", "holo"], "grp": ["std", "wrapped"], "und": ["canister", "none"]},
}
EXTRAS = {
    "scrap": ["rivets", "tape", "pipes", "chain", "hose", "spikes", "plates", "teeth"],
    "foundry": ["rivets", "gauge", "coils", "pipes", "tank", "plates", "bands"],
    "meridian": ["rail", "sling", "plates", "light", "laser"],
    "neon": ["horns", "coils", "panel", "vents", "antenna", "fins"],
    "relic": ["crest", "vents", "gem", "panel", "bands", "fins"],
    "hollow": ["antenna", "stripes", "gem", "ribs", "veins", "spines"],
    "oldworld": ["bands", "hammer", "ramrod", "engraving", "inlay"],
    "proto": ["gauge", "buttons", "screen", "tank", "hose", "coils"],
}
# maker-specific overrides of the part pools (the look of a people's guns: a scrapper's pipe barrel, a relic's vents)
FACTION_PART_BIAS = {
    "scrap": {"bar": {"pipe": 3, "heavy": 2, "finned": 1.5, "shroud": 0.3, "coil": 0, "vented": 0.5}, "mz": {"brake": 2, "suppressor": 0.5},
              "stk": {"wire": 2.5, "heavy": 1.5, "skeletal": 0.3, "padded": 0.2}, "sgt": {"iron": 3, "scope": 0.4, "holo": 0, "dot": 0.3},
              "grp": {"wrapped": 2.5, "angled": 1}, "mag": {"drum": 1.5}},
    "foundry": {"bar": {"finned": 2, "heavy": 1.5, "twin": 1.2}, "mz": {"comp": 2, "brake": 1.5}, "mag": {"drum": 2, "pan": 1.8, "belt": 2},
                "stk": {"wood": 3, "heavy": 1.5}, "sgt": {"iron": 2, "scope": 1, "holo": 0, "dot": 0.2}, "grp": {"wood": 3}},
    "meridian": {"bar": {"shroud": 1.8, "std": 1.5, "long": 1.3, "pipe": 0, "coil": 0}, "mz": {"suppressor": 1.8, "flash": 1.6},
                 "stk": {"skeletal": 1.6, "padded": 1.6, "fold": 1.4}, "sgt": {"dot": 1.6, "scope": 1.5, "holo": 1.4},
                 "und": {"foregrip": 1.6, "bayonet": 1.4, "rail": 1.5}},
    "neon": {"bar": {"coil": 3, "vented": 2, "pipe": 0, "finned": 0.4}, "mz": {"coil_tip": 3, "crystal": 2},
             "sgt": {"holo": 3, "crystal": 2, "iron": 0.3, "scope": 0.6}, "stk": {"skeletal": 2, "none": 1.5, "wood": 0}},
    "relic": {"bar": {"vented": 3, "long": 1.5, "pipe": 0, "coil": 0.4}, "mz": {"crystal": 2, "brake": 1.5},
              "sgt": {"crystal": 2.5, "iron": 1.5, "holo": 0, "dot": 0}, "stk": {"wood": 1.5, "skeletal": 1.5, "wire": 0}, "mag": {"long": 2}},
    "hollow": {"bar": {"coil": 3, "pipe": 0, "finned": 0}, "mz": {"crystal": 2.5, "prong": 1.5, "coil_tip": 1.5},
               "sgt": {"eye": 4, "crystal": 1.5, "holo": 0}, "grp": {"chitin": 3, "bone": 2}, "stk": {"chitin": 4, "padded": 0, "wood": 0},
               "und": {"blade": 3}},
    "oldworld": {"bar": {"long": 2, "std": 2, "coil": 0, "shroud": 0, "vented": 0}, "mz": {"none": 4, "flare": 1, "suppressor": 0, "flash": 0},
                 "stk": {"wood": 6, "skeletal": 0, "padded": 0, "fold": 0}, "sgt": {"iron": 5, "dot": 0, "holo": 0, "scope": 0.6},
                 "grp": {"wood": 5}, "mag": {"tube": 2, "drum": 0, "pan": 0}, "und": {"light": 0, "rail": 0}},
    "proto": {"bar": {"coil": 3}, "mz": {"coil_tip": 2, "prong": 2}},
}
# a maker's archetype that has its own look in the concept art: its palettes (weights) instead of the maker's general ones
ARCH_PALS = {("foundry", "minigun"): {"foundry_copper": 1.0, "foundry_steam": 0.6}, ("foundry", "smg"): {"foundry_blued": 1.0, "foundry_copper": 0.5},
             ("hollow", "railgun"): {"hollow_teal": 1.0}, ("hollow", "sniper"): {"hollow_magenta": 1.0, "hollow_teal": 0.25},
             ("hollow", "raygun"): {"hollow_crimson": 1.0, "hollow_bone": 0.3}, ("proto", "projector"): {"proto_teal": 1.0, "proto_hazard": 0.4},
             ("oldworld", "blunderbuss"): {"old_walnut_iron": 1.0, "old_black_brass": 0.4}, ("oldworld", "shotgun"): {"old_black_brass": 1.0,
             "old_walnut_iron": 0.6}, ("scrap", "spear"): {"scrap_bare": 1.0, "scrap_rust": 0.4},
             ("scrap", "shotgun"): {"scrap_copper_iron": 1.0, "scrap_copper_plum": 0.6, "scrap_rust": 0.4, "scrap_molten": 0.12, "scrap_bare": 0.25}, ("meridian", "rifle"): {"meridian_service": 1.0,
             "meridian_copper": 0.6, "meridian_polymer": 0.5, "meridian_desert": 0.3}}
PATTERNS = ["plain", "rust", "molten", "hazard", "tape", "riveted", "engraved", "soot", "camo", "two_tone", "worn", "circuit",
            "lacquer", "glyph", "veins", "chitin", "grain", "lab"]


# --------------------------------------------------------------------------------------------- helpers
def _wpick(rng, d):
    """A key of d chosen by its weights (dict or list of (key, w))."""
    items = list(d.items()) if isinstance(d, dict) else list(d)
    tot = sum(max(0.0, w) for _, w in items)
    if tot <= 0:
        return items[0][0] if items else None
    r = rng.random() * tot
    for k, w in items:
        r -= max(0.0, w)
        if r <= 0:
            return k
    return items[-1][0]


def _roll(rng, lo_hi, q=0.5):
    """A value in [lo, hi], nudged toward the top by quality q (0..1)."""
    lo, hi = lo_hi
    t = rng.random() * 0.75 + q * 0.25
    return lo + (hi - lo) * min(1.0, t)


# a maker's own way with one archetype (on top of FACTION_PART_BIAS): the Consortium's trench gun on its drum
# (concept_tomygun_00, concept_steampunk_00)
MAKER_ARCH_PART_BIAS = {("foundry", "smg"): {"mag": {"drum": 6.0, "pan": 0.5}}}
# ... and what it does to that kind's numbers, beyond the parts: an Old World pistol is a flintlock - one heavy ball, loaded
# down the muzzle; a cylinder holds what a cylinder holds, however old its maker (factors; "holds": exactly so many rounds)
MAKER_ARCH_STAT = {
    ("oldworld", "pistol"): {"holds": 1, "dmg": 2.4, "rl": 1.5, "rec": 1.6, "noise": 1.15, "smoke": True, "value": 0.6},
    ("oldworld", "revolver"): {"mag": 1.7},
}


def breaks_open(w):
    """A double gun, or the old world's great one with four barrels in two pairs (concept_special_shotgun_00): no magazine -
    broken open at the breech, a shell for each barrel (the browser draws and loads it so: web/js/weapons/guns.js
    doubleShotgun, reload.js).  How many shells it holds, or 0."""
    pt = w.get("pt") or {}
    if w.get("a") != "shotgun" or pt.get("mag") not in ("tube", "none") or not (pt.get("bar") == "twin" or w.get("f") == "oldworld"):
        return 0
    return 4 if w.get("f") == "oldworld" and w.get("pk") == "old_black_brass" else 2


def _part(rng, fk, ak, slot):
    pool = (ARCH_PARTS.get(ak) or {}).get(slot)
    if not pool:
        return None
    bias = (FACTION_PART_BIAS.get(fk) or {}).get(slot) or {}
    ab = (MAKER_ARCH_PART_BIAS.get((fk, ak)) or {}).get(slot) or {}
    w = {}
    for p in pool:
        w[p] = w.get(p, 0.0) + bias.get(p, 1.0) * ab.get(p, 1.0)
    if sum(w.values()) <= 0:
        return pool[0]
    return _wpick(rng, w)


def rarity_roll(rng, luck=0.0):
    """0..4: luck (0 = ordinary shop / loot, 1 = a fine armoury, a legend's cache) shifts the weights up."""
    w = [RARITY_W[i] * (1.0 + luck * i * 0.9) ** (1.0 if i else 0.0) for i in range(5)]
    if luck > 0:
        w[0] *= max(0.15, 1.0 - luck * 0.6)
    return _wpick(rng, list(enumerate(w)))


def pick_faction(rng, culture=None, tech=0.5, allow_alien=False):
    """A maker for a weapon met among this people at this level of technology."""
    w = {}
    for fk, F in FACTIONS.items():
        if fk == "hollow" and not allow_alien:
            continue
        cw = F["cultures"].get(culture, 0.0) if culture else 0.3
        if cw <= 0 and culture:
            cw = 0.012                                  # trade, plunder, travellers: anything turns up somewhere
        if tech + 0.12 < F["tech"]:
            cw *= max(0.0, 1.0 - (F["tech"] - tech) * 4.0)   # a people far behind a maker's technology rarely sees one
        w[fk] = cw
    return _wpick(rng, w) or "oldworld"


def pick_archetype(rng, fk, tech=0.5, kinds=None, exclude=()):
    F = FACTIONS[fk]
    w = {}
    for ak, wt in F["arch"].items():
        A = ARCH[ak]
        if ak in exclude or (kinds and A["kind"] not in kinds):
            continue
        if A["tech"] > tech + 0.18:
            wt *= max(0.0, 1.0 - (A["tech"] - tech) * 3.0)
        w[ak] = wt
    if not w:
        return None
    return _wpick(rng, w)


# --------------------------------------------------------------------------------------------- generation
def _roots(words):
    """The stems of a name's words (their first four letters), to keep a name from saying the same thing twice."""
    out = set()
    for part in str(words or "").lower().replace("'s", "").replace("-", " ").split():
        part = part.strip("'")
        if len(part) >= 4:
            out.add(part[:4])
    return out


def generate(seed=None, faction=None, archetype=None, rarity=None, tech=None, culture=None, luck=0.0, rng=None, kinds=None,
             name=None, quality=None, palette=None):
    """One weapon instance (an item dict).  Everything not given is rolled from the seed (or rng): the same seed and
    arguments always give the same weapon."""
    if seed is None:
        seed = (rng or random).getrandbits(32)
    seed = int(seed) & 0xffffffff
    R = random.Random(hash64(seed, "weapon", GEN_VERSION))
    tech = 0.6 if tech is None else max(0.0, min(1.0, float(tech)))
    fk = faction if faction in FACTIONS else pick_faction(R, culture, tech, allow_alien=bool(faction == "hollow"))
    ak = archetype if archetype in ARCH else pick_archetype(R, fk, tech, kinds=kinds)
    if ak is None:
        ak = "knife" if not kinds or "melee" in kinds else "pistol"
    F, A = FACTIONS[fk], ARCH[ak]
    r = int(rarity) if rarity is not None else rarity_roll(R, luck)
    r = max(0, min(4, r))
    q = quality if quality is not None else (r / 4.0) * 0.7 + R.random() * 0.3
    pal_key = _wpick(R, ARCH_PALS.get((fk, ak), F["pals"]))
    if palette in PAL:
        pal_key = palette                       # (forced: the gallery's look-alikes of the concept art)
    pal = PAL[pal_key]
    kind = A["kind"]
    # ---- parts
    pt = {}
    if kind != "melee":
        for slot in ("bar", "mz", "mag", "stk", "sgt", "grp", "und"):
            v = _part(R, fk, ak, slot)
            if v is not None:
                pt[slot] = v
    pt["bdy"] = R.randrange(4)
    pt["x"] = []
    xs = list(EXTRAS.get(fk, []))
    R.shuffle(xs)
    nx = 1 + (1 if R.random() < 0.6 else 0) + (1 if r >= 2 and R.random() < 0.5 else 0)
    pt["x"] = sorted(xs[:nx])
    if kind == "melee":
        pt["hd"] = R.randrange(4)                       # head / blade variant
        pt["gd"] = R.randrange(3)                       # guard variant
        pt["hl"] = R.randrange(3)                       # handle variant
    # ---- traits and element
    lo, hi = RARITY_TRAITS[r]
    nt = R.randint(lo, hi)
    pool = [t for t, T in TRAITS.items() if kind in T["kinds"] or (kind == "energy" and "gun" in T["kinds"] and t != "silent")]
    if ak == "shockstick":
        pool = [t for t in pool if t in ("heavy", "light", "rugged", "merciful", "chain", "longreach")]
    if ak == "whip":
        pool = [t for t in pool if t in ("light", "rugged", "keen", "longreach", "bloodletter")]
    R.shuffle(pool)
    traits = []
    for t in pool:
        if len(traits) >= nt:
            break
        if (t == "merciful" and "heavy" in traits) or (t == "heavy" and "light" in traits) or (t == "light" and "heavy" in traits):
            continue
        if t == "silent" and ak in ("shotgun", "blunderbuss", "minigun", "railgun"):
            continue
        traits.append(t)
    el = None
    if A["dt"] not in ("shock",) and kind != "melee" or ak in ("sword", "spear", "knife", "baton", "mace", "whip") and fk in ("neon", "relic", "hollow"):
        if R.random() < F.get("el_p", 0.05) + r * 0.07:
            el = _wpick(R, F["el"])
    # ---- the numbers
    st = {"dt": A["dt"], "skill": A["skill"], "hand": A["hand"], "pel": 1, "auto": False, "bleed": 1.0, "stun": 0.0}
    S = F["stat"]
    st["dmg"] = _roll(R, A["dmg"], q) * S.get("dmg", 1.0) * RARITY_DMG[r]
    st["wt"] = _roll(R, A["wt"], 1 - q) * S.get("wt", 1.0)
    st["noise"] = A["noise"]
    st["dur"] = int(A["dur"] * S.get("dur", 1.0))
    st["cpr"] = round(min(0.99, F["cpr"] + (0.08 if kind == "energy" else 0.0) + (0.05 if ak in ("minigun", "railgun", "projector") else 0.0)
                          - (0.12 if kind == "melee" and ak != "shockstick" else 0.0)), 3)
    st["tech"] = round(max(A["tech"], F["tech"] * (0.6 if kind == "melee" else 1.0)), 3)
    if kind == "melee":
        st["spd"] = _roll(R, A["spd"], q)
        st["reach"] = _roll(R, A["reach"], q)
        st["rof"] = st["spd"]
        if ak == "shockstick":
            st["shk"] = _roll(R, A["shk"], q) * (1.0 + r * 0.06)
            st["mag"] = int(round(_roll(R, A["mag"], q)))
            st["rl"] = _roll(R, A["rl"], 1 - q)
            st["ammo"] = AMMO["battery"]
        else:
            st["ammo"] = None
    else:
        st["rof"] = _roll(R, A["rof"], q) * S.get("rof", 1.0)
        st["auto"] = R.random() < A.get("auto", 0.0)
        st["mag"] = _roll(R, A["mag"], q) * S.get("mag", 1.0)
        st["rl"] = _roll(R, A["rl"], 1 - q) * S.get("rl", 1.0)
        st["spr"] = _roll(R, A["spr"], 1 - q) * S.get("spr", 1.0)
        st["ads"] = st["spr"] * 0.55
        st["rng"] = _roll(R, A["rng"], q)
        st["rec"] = _roll(R, A["rec"], 1 - q) * S.get("rec", 1.0)
        st["jam"] = S.get("jam", 0.0)
        st["pel"] = int(round(_roll(R, A["pel"], q))) if A.get("pel") else 1
        if A.get("chg"):
            st["chg"] = _roll(R, A["chg"], 1 - q)
        st["pen"] = {"bullet_lo": 0.35, "bullet_hi": 0.65, "pellet": 0.15, "kinetic": 0.95, "plasma": 0.5, "shock": 0.2}.get(A["dt"], 0.4)
        # ammunition: by the maker's own habits
        ac = A["ammo"]
        if fk == "scrap" and ac in ("pistol", "rifle"):
            ac = "scrap"
        elif fk == "oldworld" and ak in ("pistol",):
            ac = "shot"
        elif fk == "oldworld" and ak in ("revolver", "rifle", "sniper"):
            ac = "cartridge"
        elif fk in ("neon", "relic") and ak in ("pistol", "smg", "rifle", "sniper"):
            ac = "cell"
        elif fk == "hollow" and ac in ("cell", "rail", "heavy", "rifle", "pistol"):
            ac = "lumen"
        elif fk == "proto" and ak == "railgun":
            ac = "rail"
        st["ammo"] = AMMO.get(ac)
        # energy makers turn a gun into an energy weapon: bolts, not bullets
        if F.get("energy") and kind == "gun" and ak not in ("shotgun", "minigun", "blunderbuss"):
            st["skill"] = "energy"
            st["dt"] = "kinetic" if fk == "relic" and ak in ("rifle", "sniper") else "plasma"
            st["noise"] = A["noise"] * 0.6
        if fk == "hollow" and ak == "raygun":
            st["dt"] = R.choice(["plasma", "shock", "neural", "plasma"])
        if ak == "projector":
            st["dt"] = R.choice(["shock", "shock", "cryo", "burn"])
        if A.get("smoke"):
            st["smoke"] = True
        if A.get("beam"):
            st["beam"] = True
    # parts' effect
    for slot, v in pt.items():
        if slot in ("x", "bdy", "hd", "gd", "hl"):
            continue
        mod = PART_STAT.get((slot, v))
        if mod:
            _apply_mod(st, mod)
    for t in traits:
        _apply_mod(st, TRAITS[t])
    if "silent" in traits and kind == "gun" and pt.get("mz") != "suppressor":
        pt["mz"] = "suppressor"
    if "twin" in traits and kind == "gun" and pt.get("bar") not in ("twin",) and ak in ("shotgun", "pistol", "revolver", "rifle", "smg"):
        pt["bar"] = "twin"
    own = MAKER_ARCH_STAT.get((fk, ak)) or {}
    for k, v in own.items():
        if k in st and k not in ("holds", "smoke"):
            st[k] *= v
    if own.get("smoke"):
        st["smoke"] = True
    holds = own.get("holds") or breaks_open({"a": ak, "f": fk, "pk": pal_key, "pt": pt})
    if holds:
        st["mag"] = holds
        if ak == "shotgun":
            # broken open and shut again: quicker than a tube filled shell by shell - and full loads for the few it holds
            st["rl"] *= 0.62 if holds == 2 else 0.95
            st["dmg"] *= 1.15 if holds == 2 else 0.95
    if el:
        E = ELEMENTS[el]
        st["el"] = el
        st["elp"] = round(min(0.95, 0.18 + r * 0.1 + (0.25 if kind == "energy" else 0.0)), 3)
        st["eld"] = round(st["dmg"] * (0.35 + r * 0.05), 2)
    if ak == "shockstick":
        st["el"] = "shock"
    # tidy and clamp
    st["dmg"] = round(st["dmg"], 2)
    st["wt"] = round(st["wt"], 2)
    st["rof"] = round(max(0.15, st["rof"]), 3)
    if "mag" in st:
        st["mag"] = max(1, int(round(st["mag"])))
    for k in ("rl", "spr", "ads", "rng", "rec", "spd", "reach", "chg", "shk", "noise", "jam", "pen"):
        if k in st:
            st[k] = round(max(0.0, st[k]), 3)
    if "spr" in st:
        st["spr"] = max(0.05, st["spr"])
        st["ads"] = max(0.03, min(st["spr"], st.get("ads", st["spr"] * 0.55)))
    st["dur"] = int(st["dur"])
    if st.get("ammo") and st.get("mag"):
        st["per"] = shots_per({"st": st})
    # ---- the finish
    pat = _wpick(R, F["pats"])
    if pal_key == "scrap_molten":
        pat = "molten"
    wear = round(min(1.0, max(0.0, (0.55 if fk == "scrap" else 0.25) + R.uniform(-0.25, 0.3) - r * 0.06)), 3)
    lo_len, hi_len = A["len"]
    sz = round(R.uniform(0.94, 1.08), 3)
    pc = R.choice(F["pc"])
    if el:
        pc = ELEMENTS[el]["col"]
    elif st.get("dt") == "plasma" and pal.get("g"):
        pc = pal["g"]
    glow = pal.get("g")
    if el and kind != "melee" and fk not in ("oldworld", "meridian", "foundry", "scrap"):
        glow = ELEMENTS[el]["col"]
    # ---- the name
    leg = LEGENDARY.get((fk, ak)) if r == 4 else None
    model = R.choice(F["models"])
    nouns = MAKER_NOUNS.get((fk, ak)) or A["nouns"]
    noun = R.choice(nouns)
    if leg:
        nm = leg[0]
        fl = leg[1]
    else:
        pre = R.choice(F["pre"]) if r >= 1 or R.random() < 0.35 else None
        if el and R.random() < 0.6:
            pre = ELEMENTS[el]["name"]
        # never the same root twice in a name ("Widow's Widowmaker", "Choir-Tuned Choir-Spike")
        if _roots(model) & _roots(noun):
            alts = [x for x in nouns if not (_roots(model) & _roots(x))]
            if alts:
                noun = R.choice(alts)
        if pre and _roots(pre) & (_roots(model) | _roots(noun)):
            alts = [x for x in F["pre"] if not (_roots(x) & (_roots(model) | _roots(noun)))]
            pre = R.choice(alts) if alts else None
        nm = " ".join([w for w in (pre, model, noun) if w])
        fl = None
    if name:
        nm = name
    # the weapon's identity (how the browser asks for it and caches its model): its seed and everything that was forced on
    # the roll - the same seed made by another maker, as another archetype or rarity, is another weapon
    wid = "%08x" % (hash64(seed, fk, ak, r, round(tech, 2), nm) & 0xFFFFFFFF)
    w = {"v": GEN_VERSION, "id": wid, "s": seed, "f": fk, "a": ak, "r": r, "lv": round(tech, 3),
         "pal": {k: v for k, v in pal.items()}, "pk": pal_key, "pt": pt, "pat": pat, "wr": wear, "sz": sz, "el": el, "tr": traits,
         "pc": pc, "gl": glow, "st": st, "nm": nm, "nn": noun, "mf": F["name"], "fl": fl, "len": round(_roll(R, (lo_len, hi_len), 0.5) * sz, 1)}
    value = A["val"] * F["stat"].get("val", 1.0) * RARITY_VAL[r] * (0.85 + 0.3 * q)
    if A["kind"] != "melee":
        value *= (st["dmg"] * max(1, st["pel"]) / (sum(A["dmg"]) / 2.0 * (sum(A.get("pel", (1, 1))) / 2.0))) ** 0.6
    value *= own.get("value", 1.0)
    if value > 900.0:
        value = 900.0 * (value / 900.0) ** 0.62    # (the rarest things are dear, not beyond every purse there is)
    inst = {"k": A["key"], "n": 1, "d": st["dur"], "w": w, "name": nm, "value": round(max(2.0, value), 2)}
    if st.get("mag") and st.get("ammo"):
        inst["ld"] = st["mag"] if ak == "shockstick" else 0
    return inst


def _apply_mod(st, mod):
    for k, v in mod.items():
        if k in ("name", "kinds", "desc"):
            continue
        if k == "pel_x":
            st["pel"] = max(1, int(st.get("pel", 1))) * int(v)
        elif k in ("pen",):
            st[k] = st.get(k, 0.4) + v
        elif k in ("arc", "bash"):
            st[k] = st.get(k, 0) + v
        elif k == "stun":
            st[k] = max(st.get(k, 0.0), v)
        elif k == "zoom":
            st["zoom"] = v
        elif k in st:
            st[k] = st[k] * v
        elif k == "bleed":
            st["bleed"] = st.get("bleed", 1.0) * v
        elif k == "jam":
            st["jam"] = st.get("jam", 0.0) * v


# --------------------------------------------------------------------------------------------- the Shock Stick
# One fixed weapon per archetype - the look a base key wears where there is no weapon instance to show (the creative
# palette, a recipe's output): each by the maker that best stands for it, at a fine rarity.
DEMO_MAKERS = {"pistol": "meridian", "revolver": "oldworld", "smg": "foundry", "rifle": "meridian", "sniper": "hollow",
               "shotgun": "oldworld", "blunderbuss": "oldworld", "minigun": "foundry", "railgun": "proto", "raygun": "hollow",
               "plasma": "neon", "projector": "proto", "knife": "scrap", "sword": "relic", "machete": "scrap", "axe": "scrap",
               "spear": "scrap", "club": "oldworld", "mace": "relic", "baton": "meridian", "whip": "oldworld"}
_DEMOS = None


def demo_specs():
    """{"wpn_<archetype>": spec} - deterministic, made once."""
    global _DEMOS
    if _DEMOS is None:
        out = {}
        for a in ARCH:
            if a == "shockstick":
                out["wpn_" + a] = make_shock_stick(seed=7)["w"]
                continue
            f = DEMO_MAKERS.get(a) or "meridian"
            out["wpn_" + a] = generate(seed=hash64("demo", a) & 0xFFFFFFFF, faction=f, archetype=a, rarity=2, tech=0.95)["w"]
        _DEMOS = out
    return _DEMOS


def make_shock_stick(seed=None, rng=None):
    """The player's Shock Stick (starter kit 6): a Consortium livestock prod - a hazard-banded handle with the trigger and
    the battery, a long insulated shaft, a copper coil and two steel prongs at the tip.  A common foundry shockstick with
    its name and finish fixed, its charge full."""
    if seed is None:
        seed = 0x5C0C5717 ^ ((rng or random).getrandbits(16) if rng is not None else 0)
    inst = generate(seed=seed, faction="foundry", archetype="shockstick", rarity=1, tech=0.6, name="Shock Stick", quality=0.55)
    w = inst["w"]
    w["pk"] = "foundry_copper"
    w["pal"] = dict(PAL["foundry_copper"])
    w["pal"]["a"] = ["#b8901c", "#e0b830", "#f8d860"]          # the hazard band's yellow
    w["pat"] = "hazard"
    w["wr"] = 0.18
    w["tr"] = []
    w["el"] = None
    w["pt"]["x"] = ["coils", "gauge"]
    w["pt"]["bdy"] = 0
    w["pt"]["hd"] = 0
    w["pt"]["gd"] = 1
    w["pt"]["hl"] = 1
    w["pc"] = "#9ad8ff"
    w["gl"] = "#9ad8ff"
    st = w["st"]
    st.update({"dmg": 2.0, "dt": "shock", "shk": 0.58, "spd": 1.35, "reach": 2.55, "mag": 24, "rl": 2.0, "ammo": AMMO["battery"],
               "wt": 1.05, "noise": 0.45, "el": "shock", "stun": 0.0, "dur": 2400, "cpr": 0.12, "skill": "melee", "hand": "prod"})
    st["per"] = shots_per(w)                                    # (one pack fills it)
    w["mf"] = FACTIONS["foundry"]["name"]
    w["fl"] = "A Consortium livestock prod: two steel prongs, a trigger, a battery that bites. Built for cattle."
    w["nm"] = w["nn"] = "Shock Stick"
    inst["name"] = "Shock Stick"
    inst["d"] = st["dur"]
    inst["ld"] = st["mag"]
    inst["value"] = 55.0
    return inst


# --------------------------------------------------------------------------------------------- older items
# The weapons of earlier versions (fixed items) - what each becomes when its owner wakes in this one
LEGACY = {
    "flintlock_pistol": ("oldworld", "pistol"), "musket": ("oldworld", "rifle"), "revolver": ("foundry", "revolver"),
    "unmarked_pistol": ("meridian", "pistol"), "rifle": ("meridian", "rifle"), "shotgun": ("oldworld", "shotgun"),
    "short_sword": ("oldworld", "sword"), "long_sword": ("oldworld", "sword"), "mace": ("oldworld", "mace"),
    "war_axe": ("oldworld", "axe"), "spear": ("oldworld", "spear"), "club": ("oldworld", "club"), "dagger": ("oldworld", "knife"),
    "switchblade": ("meridian", "knife"), "shiv": ("scrap", "knife"),
}


def upgrade_legacy(inst, culture=None, tech=0.5, seed=None):
    """A procedural weapon standing in for an old fixed one (None if it isn't one of them)."""
    m = LEGACY.get(inst.get("k")) if isinstance(inst, dict) else None
    if m is None:
        return None
    fk, ak = m
    makers = culture_makers(culture) if culture else {}
    if makers:
        for f2 in sorted(makers, key=lambda f: -makers[f]):
            if ak in FACTIONS[f2]["arch"]:
                fk = f2
                break
    if seed is None:
        seed = hash64(inst.get("k"), inst.get("d", 0), culture or "", id(inst)) & 0xffffffff
    out = generate(seed=seed, faction=fk, archetype=ak, rarity=0 if inst.get("k") not in ("long_sword", "rifle") else 1, tech=tech)
    if inst.get("fav"):
        out["fav"] = True
    return out


# --------------------------------------------------------------------------------------------- reading a weapon
def spec(inst):
    """The generated spec of an instance ("w"), or None for anything else."""
    if isinstance(inst, dict):
        w = inst.get("w")
        if isinstance(w, dict) and isinstance(w.get("st"), dict):
            return w
    return None


def stats(inst):
    w = spec(inst)
    return w["st"] if w else None


def is_weapon(inst):
    return spec(inst) is not None


def shots_per(w):
    """How many shots one item of its ammunition gives this weapon (its spec)."""
    st = w["st"]
    per = PER_ITEM.get(st.get("ammo"), 1)
    if per <= 0:
        return max(1, int(st.get("mag") or 1))
    return per * 3 if per > 1 and st.get("beam") else per


def items_for(w, shots):
    """How many items of its ammunition that many shots take."""
    return int(math.ceil(max(0, shots) / float(shots_per(w))))


def fill(inst, have):
    """Load a weapon as far as `have` items of its ammunition go.  Returns (items used, shots put in)."""
    w = spec(inst)
    st = w["st"] if w else {}
    if not st.get("mag") or not st.get("ammo") or have <= 0:
        return 0, 0
    try:
        ld = max(0, int(inst.get("ld", 0) or 0))
    except (TypeError, ValueError):
        ld = 0
    need = int(st["mag"]) - ld
    if need <= 0:
        return 0, 0
    used = min(int(have), items_for(w, need))
    put = min(need, used * shots_per(w))
    inst["ld"] = ld + put
    return used, put


def kind_of(inst):
    w = spec(inst)
    return ARCH[w["a"]]["kind"] if w and w.get("a") in ARCH else None


def describe(inst, article=True):
    """'a scrap pistol', 'an alien raygun', 'a shock stick' - what people call it."""
    w = spec(inst)
    if not w:
        return "a weapon"
    ak = w.get("a")
    if ak == "shockstick":
        s = "shock stick"
    else:
        adj = FACTIONS.get(w.get("f"), {}).get("adj", "")
        noun = ARCH.get(ak, {}).get("noun", "weapon").lower()
        s = ("%s %s" % (adj, noun)).strip()
    if not article:
        return s
    return ("an " if s[:1] in "aeiou" else "a ") + s


def threat(inst):
    """0..1: how frightening it is to see pointed at you (a firearm most, a shock stick and a whip much less)."""
    w = spec(inst)
    if not w:
        return 0.0
    st = w["st"]
    k = ARCH.get(w.get("a"), {}).get("kind")
    base = {"gun": 0.85, "energy": 0.9, "melee": 0.45}.get(k, 0.4)
    if w.get("a") in ("shockstick", "whip", "baton"):
        base = 0.42
    dps = st.get("dmg", 5) * max(1, st.get("pel", 1)) * st.get("rof", 1)
    return round(min(1.0, base * (0.75 + min(0.5, dps / 160.0))), 3)


def ammo_name(key):
    return {"ammo_pistol": "pistol rounds", "ammo_rifle": "rifle rounds", "ammo_heavy": "heavy rounds", "shell": "shells",
            "ammo_scrap": "scrap slugs", "lead_shot": "lead shot", "cartridge": "cartridges", "cell_energy": "energy cells",
            "lumen_cell": "lumen cells", "rail_slug": "rail slugs", "battery_pack": "battery packs"}.get(key, key or "nothing")


def client_spec(inst):
    """What the browser needs to build, animate and describe a weapon (the whole spec, which is small)."""
    return spec(inst)


# the specs of weapons a browser has been told about by id (held, holstered, lying about): what it asks for ("wspec")
_SEEN = {}
_SEEN_MAX = 4096


def remember(inst):
    """Note a weapon's spec by its id (returns the id, or None for anything that isn't one)."""
    w = spec(inst)
    if w is None:
        return None
    wid = w.get("id")
    if wid not in _SEEN:
        if len(_SEEN) >= _SEEN_MAX:
            for k in list(_SEEN)[:_SEEN_MAX // 4]:
                _SEEN.pop(k, None)
        _SEEN[wid] = w
    return wid


def lookup(wid):
    return _SEEN.get(wid)


def card(inst):
    """The stat card the inventory tooltip and the shop show."""
    w = spec(inst)
    if not w:
        return None
    st = w["st"]
    A = ARCH.get(w["a"], {})
    out = {"name": w["nm"], "maker": w["mf"], "rarity": RARITY[w["r"]], "rc": RARITY_COL[w["r"]], "kind": A.get("noun", w["a"]),
           "dt": st.get("dt"), "el": w.get("el"), "traits": [TRAITS[t]["name"] for t in w.get("tr", []) if t in TRAITS],
           "flavour": w.get("fl"), "weight": st.get("wt")}
    if A.get("kind") == "melee":
        out.update({"damage": st["dmg"], "speed": st.get("spd"), "reach": st.get("reach")})
        if w["a"] == "shockstick":
            out.update({"power": st.get("shk"), "charges": st.get("mag"), "ammo": ammo_name(st.get("ammo"))})
    else:
        out.update({"damage": st["dmg"], "pellets": st.get("pel", 1), "rate": st.get("rof"), "mag": st.get("mag"),
                    "reload": st.get("rl"), "accuracy": round(max(0.0, 100 - st.get("spr", 2) * 9), 1), "range": st.get("rng"),
                    "ammo": ammo_name(st.get("ammo")), "auto": st.get("auto")})
    return out
