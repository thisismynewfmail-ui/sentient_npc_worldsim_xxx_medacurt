"""The weapons of weapon_concept_images/, each as the server's own generator makes it (its maker, its archetype, its palette and the
parts its picture shows): what tools/weapon_gallery.mjs lays beside the pictures and tools/viewmodel_shots.mjs puts in your hands."""
import random

from sentient.items import weapongen as WG

# (picture, maker, archetype, palette, the parts it shows; where each was seen from: CAMS in weapon_gallery.mjs)
CONCEPT = [
    ("concept_rifle_00.png", "meridian", "rifle", "meridian_service", dict(bar="std", mz="suppressor", mag="box", stk="skeletal", sgt="iron", grp="wood", und="bayonet")),
    ("concept_rifle_01.png", "foundry", "rifle", "foundry_copper", dict(bar="finned", mz="brake", mag="box", stk="wood", sgt="scope", grp="std", und="bayonet")),
    ("concept_rifle_scrap_00.png", "scrap", "rifle", "scrap_molten", dict(bar="std", mz="none", mag="drum", stk="wood", sgt="iron", grp="wood", und="bayonet")),
    ("concept_shotgun_scrap_00.png", "scrap", "shotgun", "scrap_copper_iron", dict(bar="vented", mz="brake", mag="tube", stk="wood", sgt="scope", grp="wood", und="none")),
    ("concept_tomygun_00.png", "foundry", "smg", "foundry_blued", dict(bar="std", mz="comp", mag="drum", stk="wood", sgt="iron", grp="wood", und="none")),
    ("concept_steampunk_00.png", "foundry", "smg", "foundry_copper", dict(bar="std", mz="none", mag="box", stk="wood", sgt="none", grp="wood", und="none")),
    ("concept_blunderbust_00.png", "oldworld", "blunderbuss", "old_walnut_iron", dict(bar="std", mz="flare", mag="none", stk="wood", sgt="none", grp="wood", und="none")),
    ("concept_special_shotgun_00.png", "oldworld", "shotgun", "old_black_brass", dict(bar="twin", mz="none", mag="none", stk="wood", sgt="iron", grp="wood", und="none")),
    ("concept_pistol_scrap_00.png", "scrap", "pistol", "scrap_rust", dict(bar="std", mz="suppressor", mag="box", stk="none", sgt="iron", grp="std", und="none")),
    ("concept_pistol_scrap_01.png", "scrap", "pistol", "scrap_bare", dict(bar="std", mz="suppressor", mag="box", stk="none", sgt="none", grp="wood", und="none")),
    ("concept_pistol_alien_00.png", "hollow", "raygun", "hollow_crimson", dict(bar="std", mz="none", mag="none", stk="none", sgt="none", grp="std", und="none", x=["antenna", "stripes"])),
    ("concept_sniper_alien_00.png", "hollow", "sniper", "hollow_magenta", dict(bar="long", mz="brake", mag="long", stk="chitin", sgt="none", grp="std", und="blade")),
    ("concept_railgun_alien_00.png", "hollow", "railgun", "hollow_teal", dict(bar="std", mz="none", mag="cell", stk="skeletal", sgt="none", grp="std", und="none")),
    ("concept_minigun_00.png", "foundry", "minigun", "foundry_copper", dict(bar="std", mz="none", mag="drum", stk="none", sgt="none", grp="std", und="none")),
    ("concept_experiment_00.png", "proto", "projector", "proto_teal", dict(bar="coil", mz="coil_tip", mag="canister", stk="none", sgt="none", grp="std", und="none")),
    ("concept_spear_scrap_00.png", "scrap", "spear", "scrap_bare", {}),
]


def concept_specs(seed=7):
    """The sixteen of them, in the order above; "_img" is the picture's file."""
    rng, out = random.Random(seed), []
    for img, maker, arch, palette, parts in CONCEPT:
        w = WG.generate(seed=rng.getrandbits(32), faction=maker, archetype=arch, tech=0.95, rarity=2, palette=palette)["w"]
        w["pt"].update(dict({"bdy": 0, "hd": 0, "x": []}, **parts))
        w["pat"] = "molten" if palette == "scrap_molten" else "plain"
        w["wr"], w["sz"], w["id"], w["_img"] = 0.35, 1.0, w["id"] + "_c", img
        out.append(w)
    return out
