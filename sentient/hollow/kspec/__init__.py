"""The KindSpec rows, one module a kind (sentient/hollow/kindspec.py loads and validates them; plan.md 0.3).

KINDS lists every kind in block order (kindspec.block_id): v1's 14 own the anchor blocks 472-485
(blocks.HOLLOW_DEVICE_DEFS' order), the factory's 33 own 563-595 (HOLLOW_DEVICE_DEFS2, in the selection's order).  The
order is never changed, only appended to (audit 3.2: block ids are positional; tests/test_hollow_registry.py pins them).
A row module holds `ROW = dict(...)` - plain data that imports nothing.
"""

KINDS = ("berth", "frame", "cocoon", "loom", "memory", "cradle", "organ", "dynamo", "maw", "vine", "echo", "skinvat",
         "rest", "nexus", "carousel", "tally", "shelfward", "censer", "carillon", "lavage", "drover", "consoler",
         "mimic", "lexicon", "ignition", "lung", "orrery", "spinneret", "thorn", "bellows", "bloom", "orchard",
         "arbour", "inmost", "lattice", "murmur", "galvanic", "stepmill", "galley", "yoke", "palate", "somnarium",
         "mindseye", "mirrorhands", "throatway", "vigil", "ganglion")
