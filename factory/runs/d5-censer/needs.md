# d5-censer: faults and gaps outside my seven files

## For everyone
- Measure your real spot before you design the body: `hive2/spots.py` wins over `layout.md`, and heights differ between halls (galleries 9 m clear,
  the deep pens 4 m). `from_main/columns.py` prints the free cells.
- The client manager owns `v.ember` / `v.emberDv` (the dormant ember at `K.at`): a kind that uses those names loses its own part without a word.
- A KindSpec rule on a path that is not there yet is False: `dev.st.on` does not exist until the machine is first stopped. Ask a key you publish.
- `tests/test_hollow_controls_fuzz.py --kinds <one kind>`: "I-PREFIX ran on 0 prefixes" is red for any kind without a release sequence; it is the filter, not the kind.

## 1. tests/test_hollow_controls_fuzz.py:994 (S4, FAILED decks)
Calls `ECO._fail(Hd, hd, d - 1, Hd.now())`; `sentient/hollow/economy.py` of factory-next f43b66c has no module function `_fail` (it is a method, `fail(self, d)`,
about line 2069). Reproduce: `python3 -B tests/test_hollow_controls_fuzz.py --kinds <kind> `; it ends S4 with AttributeError. Proposed: call the class's
method as economy.py itself does. The two I-CARE parts before it run and pass for the Censer; the failed-deck part runs for nobody.

## 2. web/js/hollow/fx.js:598 (`hollow_haze`)
Plays the exhale for `on: 0` too: a breath is heard to begin again as it ends. Proposed: `case 'hollow_haze': if (m.on !== 0) call('hollowExhale'); break;`.
Not worked round: the contract (integration.md, effects table) asks for both messages.

## 3. web/js/hollow/devices.js: beacons and pick boxes are fixed per kind
A body hung at `tile.g.h` is somewhere else in every hall. The Censer's beacon source writes its own `bb[0..2]` just before the manager reads them (it
works, and is said so in the code). Proposed: `K.beaconAt(dev, i, out)`, read once when the device is made. The pick box stays at the console.

## 4. sentient/hollow/devices.py `_refused`, tests/test_hollow_safety.py:739 ("each refusal is counted")
`REFUSED` keeps 500 distinct (kind, verb, why); with 47 kinds registered the suite's junk verbs reach the cap (567 with the Censer's eight verbs live) and
the dynamo's `unjam` is folded into "...", so the check counts 0. It passes on factory-next 4bf2378 only because the stubs offer one verb each: every kind that
goes live brings it on. Proposed: cap 4000 (or a cap per kind), or clear `D.REFUSED` before the dynamo's part of the test.

## 6. web/js/hollow/textures.js: HDEV_SIGIL has no `censer`
Falls back to the rest sigil. Expected with the registry stubs.

## 7. docs/factory-design/design/layout.md
The deep pens' Censer stands at z 33 (`hive2/spots.py`), not z 37.

## 8. tests/test_hollow_registry.py "live_kinds(): the 14"
Red as soon as any new kind sets `live=True` (as every builder is told to). For wp31s' coming correction of the expectations.
