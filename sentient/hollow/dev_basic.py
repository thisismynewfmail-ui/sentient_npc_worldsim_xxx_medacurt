"""The fourteen device kinds' bones: what each is called, how many it holds, where it holds a body and how (docs/hollow.md,
"hold.k kinds and poses").  The procedures - what each does to the body held in it and what it makes - are in the
dev_<kind>.py modules, which subclass these and register over them (devices.load_kinds imports this module first).
"""
import math

from .devices import Kind, register, yaw_of, DIRS


def _c(dev):
    a = dev["a"]
    return a[0] + 0.5, a[1], a[2] + 0.5


def _h(n):
    try:
        return float(n.phen.get("height", 1.7)) if n is not None else 1.7
    except Exception:
        return 1.7


@register
class Berth(Kind):
    kind = "berth"
    label = "Transport Rack - stasis berth"
    noun = "the stasis pod"
    describe = "A coffin pod of ribbed resin under a fogged green lid: the hive's store. Nothing in it ages, heals or wears."
    pose = "berth"
    touches = (("l_forearm", "pressure", 0.3), ("r_forearm", "pressure", 0.3), ("l_shin", "pressure", 0.25),
               ("r_shin", "pressure", 0.25), ("head", "pressure", 0.2))     # resin bands, the breathing mask
    free_label = "Open the pod"
    free_s = 3.0
    stasis = True
    recovery = True                     # (the vital floor's second place for a failing woman: her clock stops here)
    draw = 0.01

    def body_at(self, dev, slot, n=None):
        cx, ay, cz = _c(dev)
        dx, dz = DIRS[int(dev.get("f", 0)) & 3]
        k = 0.5 - 0.22 * _h(n)
        # head at the anchor, feet toward the next cell: she faces (lies with her head toward) -d
        return [cx + dx * k, ay + 0.12, cz + dz * k], math.atan2(dx, dz)


@register
class Frame(Kind):
    kind = "frame"
    label = "Harvest Frame"
    noun = "the harvest frame"
    describe = "An upright ribcage of black chitin; two barbed lines draw plasma up into the Lumen Gland, where it sets into gems."
    pose = "frame"
    touches = (("l_forearm", "pain", 0.35), ("r_forearm", "pain", 0.35), ("l_hand", "pressure", 0.4), ("r_hand", "pressure", 0.4),
               ("back", "pressure", 0.3), ("l_foot", "pressure", 0.3), ("r_foot", "pressure", 0.3))   # barbs, cuffs, the rest
    free_label = "Unclamp her"
    free_s = 2.5
    draw = 0.02


@register
class Cocoon(Kind):
    kind = "cocoon"
    label = "Lithic Cocoon"
    noun = "the cocoon"
    describe = "A shell of amber resin rooted by tendrils; it leaches minerals from her bones and grows geodes on its skin."
    pose = "cocoon"
    touches = (("back", "pressure", 0.5), ("l_upper_arm", "pressure", 0.4), ("r_upper_arm", "pressure", 0.4),
               ("l_thigh", "pressure", 0.4), ("r_thigh", "pressure", 0.4), ("neck", "pressure", 0.35), ("abdomen", "cold", 0.3))
    free_label = "Cut her out"
    free_s = 8.0
    draw = 0.005
    needs_power = False
    warmth = 1.2


@register
class Loom(Kind):
    kind = "loom"
    label = "Labor Loom"
    noun = "the labour loom"
    describe = "A bench of fused bone; graft sleeves of tendrils move a crowned worker's hands to make the hive's parts."
    pose = "loom"
    touches = (("l_forearm", "grab", 0.45), ("r_forearm", "grab", 0.45), ("l_hand", "grab", 0.5), ("r_hand", "grab", 0.5),
               ("neck", "pain", 0.25))                                    # the graft sleeves; the crown's cables at the nape
    free_label = "Draw her arms free"
    free_s = 3.0
    fed = False
    draw = 0.005
    exertion = 0.3

    def body_at(self, dev, slot, n=None):
        cx, ay, cz = _c(dev)
        return [cx, ay + 0.625, cz], yaw_of(dev.get("f", 0))


@register
class Memory(Kind):
    kind = "memory"
    label = "Memory Loom"
    noun = "the memory loom"
    describe = ("A reclined chair of bone under a halo of fine contact filaments resting on her hair: it reads out what she knows"
                " - her town, her roads, her people.")
    pose = "memory"
    # the halo's filaments resting on her hair (nothing pierces her: no needle, no pain), her arms along the chair's rests
    touches = (("head", "pressure", 0.1), ("l_forearm", "pressure", 0.1), ("r_forearm", "pressure", 0.1))
    free_label = "Lift the halo"
    free_s = 2.0
    draw = 0.03

    def body_at(self, dev, slot, n=None):
        cx, ay, cz = _c(dev)
        return [cx, ay + 0.5, cz], yaw_of(dev.get("f", 0))


@register
class Cradle(Kind):
    kind = "cradle"
    label = "Hush Cradle"
    noun = "the hush cradle"
    describe = "A membrane chrysalis hanging on fleshy cords; its sweet vapour sedates, and the drained and the hurt recover in it."
    pose = "cradle"
    touches = (("back", "pressure", 0.2), ("l_upper_arm", "cold", 0.2), ("l_thigh", "pressure", 0.2))   # the wet membrane
    free_label = "Cut her down"
    free_s = 3.0
    recovery = True                     # (the hive's recovery station: the vital floor's first place for a failing woman)
    draw = 0.005

    def body_at(self, dev, slot, n=None):
        cx, ay, cz = _c(dev)
        return [cx, ay - 3.6, cz], yaw_of(dev.get("f", 0))


@register
class Organ(Kind):
    kind = "organ"
    label = "Choir Organ - alcove"
    noun = "the choir organ"
    describe = "An alcove fused to pipes of bone; a resonator at her throat makes her hum, and her voice carries the hive's will."
    pose = "organ"
    touches = (("back", "pressure", 0.5), ("neck", "pressure", 0.45), ("neck", "pain", 0.3))   # the plate, the resonator sac
    free_label = "Unfasten her"
    free_s = 4.0


@register
class Dynamo(Kind):
    kind = "dynamo"
    label = "Lumen Dynamo"
    noun = "the dynamo wheel"
    describe = "A great wheel of ribs and membrane; crowned walkers turn it step after step, and its coil powers the hive."
    pose = "wheel"
    touches = (("l_foot", "pain", 0.35), ("r_foot", "pain", 0.35), ("l_shin", "pressure", 0.3), ("r_shin", "pressure", 0.3))
    slots = 3
    free_label = "Step her off the wheel"
    free_s = 2.0
    fed = False
    exertion = 0.55

    def body_at(self, dev, slot, n=None):
        f = int(dev.get("f", 0)) & 3
        walk = dev.get("walk")
        if walk and 0 <= slot < len(walk):
            c = walk[slot]                    # (the blueprint's walker cells under the axle)
            return [c[0] + 0.5, c[1] + 0.0, c[2] + 0.5], yaw_of(f)
        cx, ay, cz = _c(dev)
        ax, az = DIRS[(f + 1) & 3]            # the axle runs across the way the walkers face
        off = (-0.9, 0.0, 0.9)[slot % 3]
        return [cx + ax * off, ay - 3.0, cz + az * off], yaw_of(f)


@register
class Maw(Kind):
    kind = "maw"
    label = "Sorting Maw"
    noun = "the sorting maw"
    describe = ("An arch of fused ribs like a jaw: what is in her pockets goes into its tray, a pale light scans her, and a band of"
                " black chitin closes round her left wrist - the hive's tally of her.")
    pose = "maw"
    # at her hands only, and lightly: her pockets emptied into the tray, the band closed round her left wrist (painless)
    touches = (("l_hand", "pressure", 0.2), ("r_hand", "pressure", 0.15))
    capacity = False
    passage = True                      # (a way through, not a place to work: a failing body is let through - its ease)
    free_label = "Pull her out"
    free_s = 1.5
    draw = 0.01


@register
class Echo(Kind):
    kind = "echo"
    label = "Echo Cistern"
    noun = "the echo cistern"
    describe = ("A bell of dark glass over a woman seated upright on a low bone seat; a resonator plate rests at the side of her"
                " jaw: it makes her speak, and keeps her voice.")
    pose = "echo"
    touches = (("head", "pressure", 0.1),)      # the resonator plate at the side of her jaw - never the throat, nothing at the mouth
    free_label = "Lift the bell"
    free_s = 2.5
    draw = 0.01


class _Fixture(Kind):
    holds = False
    capacity = False
    slots = 0
    fed = False
    verbs = {}                          # (it holds nobody: its panel offers nothing)


@register
class Vine(_Fixture):
    kind = "vine"
    label = "Nutrient Vine"
    noun = "the nutrient vine"
    describe = "A glistening vine weeping grey-green gel over a chitin basin: what the hive's captives eat."
    pose = "vine"


@register
class SkinVat(_Fixture):
    kind = "skinvat"
    label = "Skin Vat"
    noun = "the skin vat"
    describe = "A vat of cloudy fluid where a human face is grown for a Mask."
    pose = "skinvat"


@register
class Rest(_Fixture):
    kind = "rest"
    label = "Rest Niche"
    noun = "the rest niche"
    describe = "A ribbed niche where one of the Hollow stands still and mends."
    pose = "rest"


@register
class Nexus(_Fixture):
    kind = "nexus"
    label = "The Cantor's Dais"
    noun = "the dais"
    describe = "A ring of glyphs that glow when the Cantor speaks for the hive."
    pose = "nexus"
