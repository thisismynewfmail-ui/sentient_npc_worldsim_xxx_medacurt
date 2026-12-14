"""The doctrine x size table (selection.md section 8, binding), as the prototype builds it.

count(kind, size, doctrine): devices built; cap(kind, size): slots a hall of that size is laid out for (the largest count
any doctrine builds at that size, plus GROW empty slots that become growth alcoves)."""
SIZES = ("small", "medium", "large")
DOCTRINES = ("harvest", "labor", "archive", "transport", "choir")
TIER_A = ("throatway", "vigil", "lung", "inmost", "carousel", "tally", "shelfward", "censer", "ignition", "orrery", "spinneret",
          "thorn", "bellows", "bloom", "orchard", "arbour", "galvanic", "stepmill", "galley", "yoke", "palate", "somnarium")
TIER_B = ("carillon", "drover", "lavage", "ganglion")
TIER_C = ("murmur", "consoler", "lattice", "mimic", "lexicon", "mindseye", "mirrorhands")
NAMES = {"harvest": ("lavage", "consoler", "murmur", "mindseye"), "labor": ("drover", "mirrorhands", "mindseye", "murmur"),
         "archive": ("lattice", "mimic", "lexicon", "mindseye", "mirrorhands"), "transport": ("carillon", "lexicon", "mimic", "consoler"),
         "choir": ("murmur", "ganglion", "consoler", "lattice")}
BASE = {
    # tier A
    "throatway": (4, 6, 8), "vigil": (6, 10, 14), "lung": (1, 1, 1), "inmost": (1, 1, 1), "carousel": (1, 1, 1), "tally": (1, 1, 1),
    "shelfward": (2, 4, 6), "censer": (1, 2, 2), "ignition": (1, 1, 1), "orrery": (1, 2, 3), "spinneret": (1, 2, 2),
    "thorn": (1, 2, 3), "bellows": (2, 3, 4), "bloom": (1, 1, 2), "orchard": (1, 1, 2), "arbour": (1, 1, 2), "galvanic": (1, 1, 2),
    "stepmill": (1, 1, 1), "galley": (1, 1, 1), "yoke": (1, 2, 2), "palate": (1, 2, 3), "somnarium": (1, 2, 3),
    # tier B
    "carillon": (1, 1, 1), "drover": (1, 1, 1), "lavage": (1, 1, 2), "ganglion": (3, 3, 5),
    # tier C
    "murmur": (1, 1, 2), "consoler": (2, 3, 4), "lattice": (1, 1, 1), "mimic": (1, 1, 2), "lexicon": (1, 1, 1), "mindseye": (1, 1, 1),
    "mirrorhands": (1, 1, 1),
    # the existing kinds (v1's counts; vaults grow; vines: surface 1 + deck 1 two + deck 3 two)
    "frame": (4, 6, 8), "cocoon": (2, 3, 4), "loom": (3, 4, 6), "organ": (3, 4, 5), "cradle": (2, 3, 4), "stand": (2, 3, 4),
    "memory": (1, 1, 1), "dynamo": (1, 1, 1), "echo": (1, 1, 1), "skinvat": (1, 1, 1), "nexus": (1, 1, 1), "maw": (1, 1, 1),
    "vine": (5, 5, 5), "vault": (8, 12, 16), "pen_up": (3, 5, 5), "pen_down": (2, 3, 3),
}
PLUS = {   # medium and large hives only (selection section 8; v2 applies the old kinds' PLUS the same way)
    "harvest": {"orrery": 2, "thorn": 2, "bellows": 2, "spinneret": 1, "bloom": 1, "orchard": 1, "censer": 1, "consoler": 1,
                "frame": 2, "cocoon": 2},
    "labor": {"galvanic": 1, "stepmill": 1, "galley": ("large", 1), "yoke": 1, "somnarium": 1, "arbour": 1, "loom": 2, "dynamo": 1},
    "archive": {"vigil": 4, "mimic": 1, "stand": 2, "memory": 1},
    "transport": {"throatway": 2, "shelfward": 2, "ignition": ("large", 1), "censer": 1, "thorn": 1},
    "choir": {"ganglion": 2, "consoler": 2, "murmur": 1, "organ": 2},
}
GROW = {"frame": 2, "orrery": 1, "spinneret": 1, "thorn": 1, "bellows": 2, "bloom": 1, "orchard": 0, "arbour": 1, "galvanic": 1,
        "yoke": 0, "somnarium": 1, "loom": 2, "cocoon": 1, "organ": 0, "shelfward": 2, "cradle": 1, "palate": 0}


def builds(kind, size, doctrine):
    if kind in TIER_A or kind in BASE and kind not in TIER_B and kind not in TIER_C:
        return True
    if kind in TIER_B:
        return size != "small" or kind in NAMES[doctrine][:2]
    if kind in TIER_C:
        if size == "large":
            return True
        if size == "medium":
            return kind in NAMES[doctrine]
        return kind in NAMES[doctrine][:2]
    return False


def count(kind, size, doctrine):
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
    return max(count(kind, size, d) for d in DOCTRINES) + GROW.get(kind, 0)


if __name__ == "__main__":
    allk = TIER_A + TIER_B + TIER_C
    for size in SIZES:
        for d in DOCTRINES:
            kinds = [k for k in allk if count(k, size, d) > 0]
            print("%-7s %-9s %2d new kinds; missing %s" % (size, d, len(kinds), [k for k in allk if k not in kinds]))
    print()
    print("%-12s %s" % ("kind", "  ".join("%-6s" % s for s in SIZES)))
    for k in allk + ("frame", "cocoon", "loom", "organ", "cradle", "dynamo", "stand", "memory", "vault"):
        print("%-12s %s" % (k, "  ".join("%-6s" % cap(k, s) for s in SIZES)))
