# WAYS0: what the nine stubs fix (for ways1-4, the eight d7 machines, d7-litter)

Branch `fp/ways0`. No name of design sections 3, 6, 7 or 10 was changed. Readings of my own are under "Decisions".

## The names

`sentient.hollow.kindspec.WORKS_KEYS = ("shunt", "hoist", "reacher", "stacks", "decanter", "sorter", "packer", "press", "litter")`,
beside `FACTORY_KEYS` (still the 33). A kind's block: `blocks.bid("hdev_" + key)` or `blocks.HOLLOW_DEVICE[key]`, never
"471 + index" (518 is the console socket). Appended only: 519-527 are pinned by the registry suite.

| key | name = label | block | anchor shape | tier | slots | client class | decks | halls |
|---|---|---|---|---|---|---|---|---|
| shunt | Shunt | 519 | cube | B | 0 | fixture | 1 2 3 | every hall with a way (18, the yard too) |
| hoist | Marrow Hoist | 520 | cube | B | 0 | hero | 3 | yard |
| reacher | Reacher | 521 | cube | B | 0 | hero | 1 3 | yard, loom_hall, flight_works |
| stacks | Ossuary Stacks | 522 | cube | B | 0 | fixture | 3 | yard |
| decanter | Decanter | 523 | cube | B | 0 | fixture | 2 3 | yard, sanguine, gut_annex |
| sorter | Sorting Crown | 524 | cube | B | 0 | hero | 3 | yard |
| packer | Packer | 525 | cube | B | 0 | fixture | 3 | yard |
| press | Husk Press | 526 | cube | B | 0 | fixture | 3 | loom_hall, wright_studio |
| litter | Litter | 527 | carpet | B | 1 | standard | 1 2 3 | the halls of the fold, wards, ring and recovery ways, the yard |

Client class: hero 14 draws / 30,000 triangles, standard 9 / 14,000, fixture 10 / 14,000 (4 far draws each). It is the `tier` of
the kind's client entry: its package may change it (one word in `kind_<key>.js`, and the row of NEW_KINDS in
tests/test_hollow_factory_client.py).

## ways1 (the yard, the placements)

* The hall key of the Marshalling Yard is written `yard` in seven rows (deck 3; its gallery on deck 2 is no hall of its own there).
  If you give the room, or the gallery, another key, change the word in `kspec/<key>.py` `hall` (and `deck` for a Shunt or a
  Decanter on the gallery), then `tools/hollow_docs.py --out <dir>` and copy its hollow.md over docs/hollow.md.
* `tests/test_hollow_registry.py` holds the layout to the rows **as soon as `table.KIND_SHAPE` knows a kind**: the shape of the
  table above, `table.slots(k)` (0; litter 1), the tier, a count of at least 1 in some hive (the 33: in every hive), and
  `litter` in `KEEPING` from the day it is in `KIND_SHAPE` (every placed kind that holds anyone, but the Maw). Nothing to edit
  there when you place them. A litter that is a station of a way and no device spec of the plan needs no `KIND_SHAPE` entry.
* After placing: `python3 -B tests/test_hollow_kind.py --respec` (tests/kinds/specs.json: the runner stands a kind the way the
  layout does; until then a Works kind stands on a bare anchor in its first hall). `tools/hive_plans.py` has a letter for each of
  the 47 kinds and none for these nine.
* The rows are not live: `stamp`, `manager` and `growth` build none, places are reserved bays, exactly as for the 33.

## ways2 (the living server)

* A machine that holds nobody has no word module: only `klines/litter.py` exists. What a Shunt's or a Press's panel answers goes
  with its code: `Done("...")` from a verb's `do`, `Dial(effect=...)`, `Controls(logs={...})`. What the women say of the ways is
  yours (`klines/ways.py`, loaded by your own code: `klines.KINDS` lists kinds only).
* `growth.ANSWERS` gives the kinds that make nothing the need they answer: stacks -> plates, silk, resin, clotsilk; decanter ->
  haem, ichor, serum, gel; shunt -> `ways`, **your need's name in `economy.needs`** (0..1, like the others). Without that key a
  Shunt scores 0 and none is grown; nothing breaks. They grow when they are live and ways1 gives them alcoves (`GROW`).
* `litter`: `session={"kind": "transit"}`, `capacity=False`, `distressing=True`, posture standing, `free_label` "Lower the litter".

## ways3, ways4 (the browser)

* The nine are in `web/js/hollow/kinds_yard.js` (their own group, imported by devices.js after `kinds_every.js`). Each is a
  `stubKind`: a box over its anchor, nothing else. No hive has one until its row is live.
* Each anchor has its sigil (`textures.js` HDEV_SIGIL) and its stuff (HDEV_BODY: shunt, hoist, reacher, stacks, packer chitin;
  decanter glass; sorter nerve; press resin; the litter a carpet).

## The nine d7 packages: your files

`sentient/hollow/kspec/<key>.py`, `sentient/hollow/dev_<key>.py`, `tests/kinds/<key>.py`, `web/js/hollow/kind_<key>.js`,
`docs/hollow-kinds/<key>.md`; the litter also `klines/litter.py` and `web/js/hollow/pose_litter.js`. Yours alone, each a stub.

* Run your kind: `tests/test_hollow_kind.py --kind <key>` (as if it were live; the last line says what the row still lacks),
  `tools/hollow_devices_gallery.mjs --kind <key> --out <dir>` (group `works`: all nine).
* The stub row says who the kind is, its block, halls, decks, power, `makes`/`eats`/`tray`, `st` keys and steps. Yours to add:
  chores, verbs (your controls write them), items, `touches=()`, service, the st keys you need more of. `noun`, `name`, `label`,
  block, slots, holds and tier are pinned by the suites; ask before you change one.
* Rates chosen here from the design (each under 5 % of a hive's balance): hoist, reacher, stacks torque 0.3; sorter torque 0.3,
  nerve 0.3; press resin 0.3 and torque 0.3 -> plates 0.2, moved by `rhythm`, a tray of 4 plates; packer lumen 0.02; decanter a
  tray of 6 each of haem, ichor, serum, gel (its 24 flasks) and no rate; shunt and litter a trickle of idle power.
  `needs_power`: reacher, decanter, sorter. `shed` (1 first, 5 last): reacher, stacks, sorter, press 2; hoist, decanter 3; shunt
  4; litter 5; the packer has its own lumen.
* A fixture with a dial: only a dial that changes **her** load needs panel_math (IN, _PROJ and the JS twin). Yours hold nobody:
  `Dial(effect="...")` is enough, and nobody has to touch the shared twins.
* After you change your row: `tools/hollow_docs.py --out <dir>` and copy its hollow.md over docs/hollow.md (or leave it to the
  closer: the suite prints that the page is behind and does not fail).

## Decisions of mine

* "The Shunt" (design, brief): `name`, `label` and block label are "Shunt", the noun "the shunt"; the article belongs to the
  sentence, as for all 47 (the registry holds label = name, and growth writes "a second <name>").
* The anchors' tag is `works` and not the kind's key: `litter` is the tag of leaf litter, and an explorer would have taken the
  step for a plant (sim/explorers.PLANTS). Nothing reads the per-kind tag of a device block.
* `alloc.py` needs no list: it staffs kinds that hold somebody and that a woman is sent to; the eight have no places, and the
  litter is a ride (`capacity=False`, transit), like the Throatway.

**Dec 23, 15:35 (coordinator): the block numbers in this paper are old. The preview contains main now; the nine stubs get 597-605, appended after the socket (596). See runs/RESUME_NOW.md, section 0.**
