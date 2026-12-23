"""The fourteen device kinds' bones: what each is called, how many it holds, where it holds a body and how (docs/hollow.md,
"hold.k kinds and poses").  The procedures - what each does to the body held in it and what it makes - are in the
dev_<kind>.py modules, which subclass these and register over them (devices.load_kinds imports this module first).

What a kind is - its label, noun and describe, its pose and slots, where it touches her, how she is freed, its power,
whether it feeds her, freezes her or mends her, its verbs - is declared once, in its KindSpec row
(sentient/hollow/kspec/<kind>.py, validated by kindspec.py: economy_minds.md 4.1).  from_spec copies the row onto the
bones class, so the class attributes are a cache of the row and nothing here repeats a value; what stays here is where
each kind holds a body (body_at).  tests/test_hollow_registry.py (R-2) proves every registered kind - the bones and the
dev_<kind>.py classes over them - agrees with its row.
"""
import copy
import math

from . import kindspec as KS
from .devices import Kind, register, harm_word, yaw_of, DIRS

# the class attributes a row gives (economy_minds.md 4.1's list, with passage and harsh): the row's own field ...
ROW_ATTRS = ("label", "noun", "describe", "pose", "slots", "free_label", "free_s", "draw", "holds", "capacity",
             "recovery", "verbs", "needs_power", "med_drift", "passage", "harsh")
# ... and its body's (a kind that holds nobody has no body: those keep the class's own - a fixture is fed nothing)
BODY_ATTRS = ("touches", "warmth", "exertion", "fed", "stasis", "conscious_floor")


def from_spec(cls):
    """Class decorator: the kind's attributes copied from its KindSpec row (kindspec.spec(cls.kind): a KeyError for a
    kind without one - never silently the defaults).  Copies, so a class attribute changed later never moves the row.  A
    row's verb that only a panel table may carry (a machine's part named for harm: the berth's `drain`, panel.harm_name)
    is its module's class's alone: the bones have no table."""
    row = KS.spec(cls.kind)
    for a in ROW_ATTRS:
        setattr(cls, a, copy.deepcopy(row[a]))
    cls.verbs = {v: c for v, c in cls.verbs.items() if c == "hive" or not harm_word(v)}
    body = row["body"]
    if body is not None:
        for a in BODY_ATTRS:
            setattr(cls, a, copy.deepcopy(body[a]))
    return cls


def _c(dev):
    a = dev["a"]
    return a[0] + 0.5, a[1], a[2] + 0.5


def _h(n):
    try:
        return float(n.phen.get("height", 1.7)) if n is not None else 1.7
    except Exception:
        return 1.7


@register
@from_spec
class Berth(Kind):
    """The Transport Rack's stasis berth: the hive's store, her clock stopped (stasis); the vital floor's second place
    for a failing woman (its recovery row)."""
    kind = "berth"

    def body_at(self, dev, slot, n=None):
        cx, ay, cz = _c(dev)
        dx, dz = DIRS[int(dev.get("f", 0)) & 3]
        k = 0.5 - 0.22 * _h(n)
        # head at the anchor, feet toward the next cell: she faces (lies with her head toward) -d
        return [cx + dx * k, ay + 0.12, cz + dz * k], math.atan2(dx, dz)


@register
@from_spec
class Frame(Kind):
    """The Harvest Frame: upright, held on the anchor's centre (Kind.body_at)."""
    kind = "frame"


@register
@from_spec
class Cocoon(Kind):
    """The Lithic Cocoon: upright in its shell (Kind.body_at); it holds without power (its row's needs_power)."""
    kind = "cocoon"


@register
@from_spec
class Loom(Kind):
    """The Labor Loom: a crowned worker seated at its bench."""
    kind = "loom"

    def body_at(self, dev, slot, n=None):
        cx, ay, cz = _c(dev)
        return [cx, ay + 0.625, cz], yaw_of(dev.get("f", 0))


@register
@from_spec
class Memory(Kind):
    """The Memory Loom: reclined in its chair, the halo's filaments resting on her hair (nothing pierces her)."""
    kind = "memory"

    def body_at(self, dev, slot, n=None):
        cx, ay, cz = _c(dev)
        return [cx, ay + 0.5, cz], yaw_of(dev.get("f", 0))


@register
@from_spec
class Cradle(Kind):
    """The Hush Cradle: the hive's recovery station, the vital floor's first place for a failing woman (its recovery
    row); it hangs below its anchor."""
    kind = "cradle"

    def body_at(self, dev, slot, n=None):
        cx, ay, cz = _c(dev)
        return [cx, ay - 3.6, cz], yaw_of(dev.get("f", 0))


@register
@from_spec
class Organ(Kind):
    """The Choir Organ's alcove: upright against its plate (Kind.body_at)."""
    kind = "organ"


@register
@from_spec
class Dynamo(Kind):
    """The Lumen Dynamo: three crowned walkers turning the wheel, on the blueprint's walker cells under the axle."""
    kind = "dynamo"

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
@from_spec
class Maw(Kind):
    """The Sorting Maw: a way through (its row's passage), at her hands only and lightly - her pockets emptied into its
    tray, the band closed round her left wrist (Kind.body_at: standing in the arch)."""
    kind = "maw"


@register
@from_spec
class Echo(Kind):
    """The Echo Cistern: seated upright on a low bone seat under the bell, the plate at the side of her jaw - never the
    throat, nothing at the mouth (Kind.body_at)."""
    kind = "echo"


class _Fixture(Kind):
    """A kind that holds nobody (its row: holds False, no slots, no body): fed nothing, and its panel offers nothing."""
    holds = False
    capacity = False
    slots = 0
    fed = False
    verbs = {}


@register
@from_spec
class Vine(_Fixture):
    kind = "vine"


@register
@from_spec
class SkinVat(_Fixture):
    kind = "skinvat"


@register
@from_spec
class Rest(_Fixture):
    kind = "rest"


@register
@from_spec
class Nexus(_Fixture):
    kind = "nexus"
