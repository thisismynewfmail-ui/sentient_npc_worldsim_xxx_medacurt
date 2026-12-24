"""The KindSpec rows, one module a kind (sentient/hollow/kindspec.py loads and validates them; plan.md 0.3).

KINDS lists every kind in block order (kindspec.block_id): v1's 14 own the anchor blocks 472-485
(blocks.HOLLOW_DEVICE_DEFS' order), the factory's 33 own 563-595 (HOLLOW_DEVICE_DEFS2, in the selection's order).  For
the kinds behind those 47 there is no rule by place: other blocks stand between (596 is the console socket), and a
kind's block is found by its name - blocks.bid("hdev_" + key), blocks.HOLLOW_DEVICE[key] - and its row's block["id"] says
the same number.  The Works' nine (kindspec.WORKS_KEYS: the eight machines of the factory's transport and the litters)
are 993-1001 that way.  The order is never changed, only appended to (audit 3.2: block ids are positional;
tests/test_hollow_registry.py pins them, and holds every row to its block's name).  A row module holds
`ROW = dict(...)` - plain data that imports nothing.
"""

KINDS = ("berth", "frame", "cocoon", "loom", "memory", "cradle", "organ", "dynamo", "maw", "vine", "echo", "skinvat",
         "rest", "nexus", "carousel", "tally", "shelfward", "censer", "carillon", "lavage", "drover", "consoler",
         "mimic", "lexicon", "ignition", "lung", "orrery", "spinneret", "thorn", "bellows", "bloom", "orchard",
         "arbour", "inmost", "lattice", "murmur", "galvanic", "stepmill", "galley", "yoke", "palate", "somnarium",
         "mindseye", "mirrorhands", "throatway", "vigil", "ganglion",
         # the Works
         "shunt", "hoist", "reacher", "stacks", "decanter", "sorter", "packer", "press", "litter")
