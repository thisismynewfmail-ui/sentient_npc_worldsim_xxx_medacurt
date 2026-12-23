# needs.md - WP-D1.3 galvanic: what the infrastructure lacks (each with a way to see it; nothing of others was edited)

## Proven
1. **tests/test_hollow_economy.py stands in for `galvanic` itself** (STANDINS, line 98: a row without a mind) before `captive_mind` is first imported. `load_klines` (captive_mind.py:523) then raises
   `ValueError: klines/galvanic.py: WORDS names 'endure', not one of the kind's modes`, reported four times: "nothing went wrong" FAILS on a tree where the real galvanic has words.
   See: run the suite on this branch. Fix, either: the suite does `from sentient.hollow import captive_mind` before `register_standins()`; or `load_klines` skips a kind whose row has no mind (a warning, no raise). Better still both, and rename the stand-in `sx_string`.
2. **tests/test_hollow_controls_fuzz.py S4** calls `economy._fail` (line 994), which does not exist: `AttributeError` on factory-next itself (4bf2378, `--kind galvanic`, log 102224).
3. **The fuzz's Walker has an empty pack**: `lay` needs metal or a chitin plate, so I-OUT's search and I-PREFIX (4 lines) cannot walk galvanic's way out. With a plate in the pack all pass (proved in my own tree). Fix: give the Walker what the verbs of the kind `need`.
4. **demo/panel/gate.py's drive** offers `override` first in a round, it frees her, and `lay/closec/lift/free` read "never offered". Driven in the order of the sequence every verb is "ok". Fix: a pass without `override` and `open` first.
5. **tests/test_hollow_captive_mind.py `sec_modes`** wants every kind's every mode reached by ONE woman alone, with its own table of scenarios: `share` (a will toward a neighbour) cannot be. Fix: factory kinds' modes from tests/kinds/<key>.py `REACH`.
6. **tests/test_hollow_captive_mind.py and test_hollow_minds2.py** check "no factory kind is live yet": red with the first live kind.
7. **tests/test_hollow_people.py** copies the web modules without pose_*.js: `ERR_MODULE_NOT_FOUND pose_carousel.js` since the stubs landed.
8. **tests/test_hollow_factory_client.py N-5b** expects `ax` for `['dynamo']` only: any live kind of several places adds itself. And "arbour: pose arbour,healer" is red on factory-next.
9. **tests/test_hollow_registry.py**: 10 lines expect 14 kinds; red on factory-next.

## Read in the code
10. **Service points** turn about the anchor cell, not the model's origin (`index.js serviceTarget`; known, `kitc`). This kind's are written in the MODEL's frame at x 0 on the middle column: right as soon as the fix lands; until then a Wright works 7 m along the row.
11. **`stool` blocks are 0.625 m high**, `SEATS.stool.h` is 0.48. This kind sits her at 0.64 by its own number (LESSONS 17).
12. **`beacons` and `pick` know no variant**: a machine with something at one end carries a beacon at both, one of them 0 (`d.kv`).
13. **The glow shader does not read vertex colour**: `ribbonStrips`' colour `k` does nothing under `S.m.glow`; one InstancedMesh with instance colours does what one wants (this kind's lights).
14. **The device gallery** stands the anchor's block in the middle of the row, where the hive builds it at the first seat: the grey-green slab behind the middle column in the pictures is that block.
