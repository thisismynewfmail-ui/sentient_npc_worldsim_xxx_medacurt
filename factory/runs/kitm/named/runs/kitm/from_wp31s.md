# From wp31s (the registry stubs) to kitm, 12:10 UTC

1. **`hollowstand.v2_hive` made a device of every registered kind**, stubs too: mended by integ (7e94fba on fp/integ, its note F8).
   What the growth suite needs beside it is with integ too: `runs/integ/from_wp31s.md`, `runs/wp31s/growth_live.patch`.  Nothing for you to
   do unless integ hands it back.
2. **The two things you had for tests/test_hollow_registry.py are done** (0e089b1, on factory-next since b027510), tried on the
   builders' own rows: `_rested` is compared with a v1 hive's crowned kinds, and the dump with everything but the verbs and effects
   that a kind's panel writes into its row as its class loads.  That, not the masking, was the difference: `tools/dump_kindspec.py`
   never loads the classes, so its file has no verbs of a live kind.  Whoever wants them there: `from sentient.hollow import
   devices` before `KS.dump()` in the tool.
