"""The doctrine x size table (layout.md 8.3, the selection's binding numbers) and the kinds' shapes.

    count(kind, size, doctrine)   devices of a kind a hive builds
    cap(kind, size)               the slots its halls are laid out for: the largest count any doctrine builds at that size,
                                  plus GROW empty slots (growth alcoves); a hall fills its first `count` slots in its fixed
                                  order and the rest stay empty bays for the hive to grow into

Every new kind is built in some hive; every large hive builds all 33 new kinds and the 14 old ones.  A doctrine's PLUS
applies to medium and large hives only (for the old kinds too: v2 is one rule).
"""
SIZES = ("small", "medium", "large")
DOCTRINES = ("harvest", "labor", "archive", "transport", "choir")

TIER_A = ("throatway", "vigil", "lung", "inmost", "carousel", "tally", "shelfward", "censer", "ignition", "orrery",
          "spinneret", "thorn", "bellows", "bloom", "orchard", "arbour", "galvanic", "stepmill", "galley", "yoke", "palate",
          "somnarium")                                                       # every hive
TIER_B = ("carillon", "drover", "lavage", "ganglion")                       # medium and large; a small hive if named
TIER_C = ("murmur", "consoler", "lattice", "mimic", "lexicon", "mindseye", "mirrorhands")   # named (medium), all (large)
NEW_KINDS = TIER_A + TIER_B + TIER_C
# the kinds v1 hives have (their blocks and device kinds exist since v1); berth and rest are counted by their own rules
OLD_KINDS = ("berth", "frame", "cocoon", "loom", "memory", "cradle", "organ", "dynamo", "maw", "vine", "echo", "skinvat",
             "rest", "nexus")
# a doctrine's own kinds: a medium hive builds tier C's named kinds, a small one tier B and C's first two named
NAMES = {"harvest": ("lavage", "consoler", "murmur", "mindseye"), "labor": ("drover", "mirrorhands", "mindseye", "murmur"),
         "archive": ("lattice", "mimic", "lexicon", "mindseye", "mirrorhands"),
         "transport": ("carillon", "lexicon", "mimic", "consoler"), "choir": ("murmur", "ganglion", "consoler", "lattice")}
BASE = {
    # tier A
    "throatway": (4, 6, 8), "vigil": (6, 10, 14), "lung": (1, 1, 1), "inmost": (1, 1, 1), "carousel": (1, 1, 1),
    "tally": (1, 1, 1), "shelfward": (2, 4, 6), "censer": (1, 2, 2), "ignition": (1, 1, 1), "orrery": (1, 2, 3),
    "spinneret": (1, 2, 2), "thorn": (1, 2, 3), "bellows": (2, 3, 4), "bloom": (1, 1, 2), "orchard": (1, 1, 2),
    "arbour": (1, 1, 2), "galvanic": (1, 1, 2), "stepmill": (1, 1, 1), "galley": (1, 1, 1), "yoke": (1, 2, 2),
    "palate": (1, 2, 3), "somnarium": (1, 2, 3),
    # tier B
    "carillon": (1, 1, 1), "drover": (1, 1, 1), "lavage": (1, 1, 2), "ganglion": (3, 3, 5),
    # tier C
    "murmur": (1, 1, 2), "consoler": (2, 3, 4), "lattice": (1, 1, 1), "mimic": (1, 1, 2), "lexicon": (1, 1, 1),
    "mindseye": (1, 1, 1), "mirrorhands": (1, 1, 1),
    # the old kinds (vines: the surface gantry, deck 1's two bays, deck 3's gut annex)
    "frame": (4, 6, 8), "cocoon": (2, 3, 4), "loom": (3, 4, 6), "organ": (3, 4, 5), "cradle": (2, 3, 4), "stand": (2, 3, 4),
    "memory": (1, 1, 1), "dynamo": (1, 1, 1), "echo": (1, 1, 1), "skinvat": (1, 1, 1), "nexus": (1, 1, 1), "maw": (1, 1, 1),
    "vine": (5, 5, 5), "pen_up": (3, 5, 5), "pen_down": (2, 3, 3),
}
PLUS = {   # medium and large hives only; ("large", n): large hives only
    "harvest": {"orrery": 2, "thorn": 2, "bellows": 2, "spinneret": 1, "bloom": 1, "orchard": 1, "censer": 1, "consoler": 1,
                "frame": 2, "cocoon": 2},
    "labor": {"galvanic": 1, "stepmill": 1, "galley": ("large", 1), "yoke": 1, "somnarium": 1, "arbour": 1, "loom": 2,
              "dynamo": 1},
    "archive": {"vigil": 4, "mimic": 1, "stand": 2, "memory": 1},
    "transport": {"throatway": 2, "shelfward": 2, "ignition": ("large", 1), "censer": 1, "thorn": 1},
    "choir": {"ganglion": 2, "consoler": 2, "murmur": 1, "organ": 2},
}
GROW = {"frame": 2, "orrery": 1, "spinneret": 1, "thorn": 1, "bellows": 2, "bloom": 1, "orchard": 0, "arbour": 1,
        "galvanic": 1, "yoke": 0, "somnarium": 1, "loom": 2, "cocoon": 1, "organ": 0, "shelfward": 2, "cradle": 1,
        "palate": 0}
VAULTS = {"small": 8, "medium": 10, "large": 10}       # ossuaries on the Vault Hall's wall

# every kind's anchor block shape (layout.md 8.2 / 8.5); the old kinds as v1
KIND_SHAPE = {
    "carousel": "cube", "tally": "cube", "shelfward": "carpet", "censer": "cube", "carillon": "cube", "lavage": "carpet",
    "drover": "cube", "consoler": "stool", "mimic": "stool", "lexicon": "chair", "ignition": "stool", "lung": "chair",
    "orrery": "carpet", "spinneret": "carpet", "thorn": "chair", "bellows": "carpet", "bloom": "carpet", "orchard": "chair",
    "arbour": "carpet", "inmost": "cube", "lattice": "chair", "murmur": "stool", "galvanic": "stool", "stepmill": "cube",
    "galley": "stool", "yoke": "cube", "palate": "chair", "somnarium": "carpet", "mindseye": "chair", "mirrorhands": "stool",
    "throatway": "carpet", "vigil": "carpet", "ganglion": "stool",
    "berth": "carpet", "frame": "carpet", "cocoon": "carpet", "loom": "stool", "memory": "chair", "cradle": "chain",
    "organ": "carpet", "dynamo": "cube", "maw": "carpet", "vine": "chain", "echo": "carpet", "skinvat": "cube",
    "rest": "carpet", "nexus": "carpet",
}
# slots per device (until the per-kind registry carries them; every other kind holds one); fixtures hold nobody
SLOTS2 = {"carousel": 6, "tally": 0, "shelfward": 10, "censer": 0, "carillon": 0, "lavage": 4, "drover": 6, "ignition": 4,
          "lung": 6, "orchard": 6, "arbour": 2, "lattice": 6, "galvanic": 8, "stepmill": 6, "galley": 8, "yoke": 2,
          "somnarium": 4, "dynamo": 3}
# anchors people are put in by being walked onto them (carpets): every one is a standing cell, reached, with a way back
WALK_IN2 = ("shelfward", "lavage", "orrery", "spinneret", "bellows", "bloom", "arbour", "somnarium", "throatway", "vigil",
            "frame", "cocoon", "organ", "echo", "maw", "rest", "nexus")
# the devices whose slots are the hive's stock (v1's CAPTIVE_KINDS and every new kind that holds anyone)
KEEPING = ("berth", "frame", "cocoon", "loom", "memory", "cradle", "organ", "dynamo", "echo", "stand", "pen") + tuple(
    k for k in NEW_KINDS if SLOTS2.get(k, 1) > 0)


def slots(kind):
    return SLOTS2.get(kind, 1)


def builds(kind, size, doctrine):
    """Does a hive of this size and doctrine build the kind at all?"""
    if kind in TIER_B:
        return size != "small" or kind in NAMES[doctrine][:2]
    if kind in TIER_C:
        if size == "large":
            return True
        if size == "medium":
            return kind in NAMES[doctrine]
        return kind in NAMES[doctrine][:2]
    return kind in BASE


def count(kind, size, doctrine):
    """Devices of `kind` a hive of this size and doctrine builds."""
    if not builds(kind, size, doctrine):
        return 0
    n = BASE[kind][SIZES.index(size)]
    if size != "small":
        p = PLUS.get(doctrine, {}).get(kind, 0)
        if isinstance(p, tuple):
            p = p[1] if size == p[0] else 0
        n += p
    return n


def cap(kind, size):
    """The slots a hall of this size is laid out for: the most any doctrine builds there, plus its growth slots."""
    return max(count(kind, size, d) for d in DOCTRINES) + GROW.get(kind, 0)
# one-slot kinds whose footprint fits a dedicated growth alcove (a 3 x 3 x 4 shell: layout.md 13.3)
ALCOVE_KINDS = ("spinneret", "bellows", "bloom", "arbour", "consoler", "murmur", "mimic", "vigil", "ganglion", "mirrorhands",
                "mindseye", "palate")
