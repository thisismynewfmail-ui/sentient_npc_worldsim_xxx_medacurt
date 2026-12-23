"""The KindSpec rows, one module a kind (sentient/hollow/kindspec.py loads and validates them; plan.md 0.3).

KINDS lists every kind in block order: the kind at index i owns the anchor block id 471 + i (the 14 here are 471-484,
blocks.HOLLOW_DEVICE_DEFS' order; the factory's 33 follow from 485 in the selection's order).  The order is never
changed, only appended to (audit 3.2: block ids are positional; tests/test_hollow_registry.py pins them).  A row module
holds `ROW = dict(...)` - plain data that imports nothing.
"""

KINDS = ("berth", "frame", "cocoon", "loom", "memory", "cradle", "organ", "dynamo", "maw", "vine", "echo", "skinvat",
         "rest", "nexus", "galvanic")
