# d5-censer: faults and gaps outside my seven files (checked again at 689b8ed, on factory-next edca05b)

## Open
1. **tests/test_hollow_kind.py, U-E (the only red line of the runner)**: "calm stands at 0.002; the row says 0.3 x 1". The check wants a steady instant line; the
   Censer makes its calm only while a breath lasts (`Kind.eco_units` 1.0 then, 0.0 otherwise). Its own checks measure it (0.3 at a breath's end, none after).
   Reproduce: `FUZZ_SEED=1834406179 python3 -B tests/test_hollow_kind.py --kind censer --only U-E`. Proposed: where `eco_units` is 0 for the bench's
   scene, use the kind's REACH entry (`REACH["calm"]`) to bring its event on, or skip the line with a word.
2. **sentient/hollow/economy.py `_targets`**: a resin cost paid by the event (row `eats` 0.0) is in no target. A Censer uses at most 1.5 a day, so two days are 3.0:
   propose `"resin": use*48 + 2 + 3.0 * (number of censers)`. Now 2.0; before the repair 14.0 with a cap of 12.
3. **tests/test_hollow_controls_fuzz.py:1006 (S4)** calls `ECO._fail`, which does not exist (it is the method `fail(self, d)`): AttributeError for every kind.
4. **sentient/hollow/devices.py `_refused` / tests/test_hollow_safety.py "each refusal is counted"**: REFUSED holds 500 distinct words; every kind that goes live fills
   it further, and the dynamo's `unjam` is folded into "...". Proposed: a cap per kind, or the test clears `D.REFUSED` first.
5. **A new tile has cfg {}**: the framework's own looks (lk_vein, lk_light, lk_haze ...) are written at their defaults by the first slider moved. The Censer's own
   three (haze, ember, lk_hue) now show the same before and after; the framework's are for the panel's owner (send the defaults with the tile, or keep only the key moved).
6. **runs/devkit/demo/panel/gate.py**: "care purge never offered" for the Censer: its scenes never hold haze. The per-kind runner's U6 reaches and proves purge.
7. **docs/factory-design/design/layout.md**: the deep pens' Censer stands at z 33 (`hive2/spots.py`), not 37.

## Settled since the first report
The exhale at `on: 0` (fx.js), a place per device for beacons (`layoutOf`), the registry's count of live kinds.
