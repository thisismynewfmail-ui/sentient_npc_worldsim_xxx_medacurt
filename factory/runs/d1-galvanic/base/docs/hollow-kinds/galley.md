# Galley (`galley`)

Status: planned, wave D1 (WP-D1.5). Its row (`sentient/hollow/kspec/galley.py`) is a stub with `live=False`: no hive
builds one, and its modules hold only the bones every kind starts from. The package that builds the kind replaces this
page with how it works.

The Hollow call it Kaeirax-Rau, "the rowing dark".

## What it is

A hull turned inside out. Crowned rowers pull eight bone oars through gaskets of flesh, and the crank between them pumps
the sap that holds every door and grille in the hive shut.

The Hollow's hydraulics - the seal-doors' rams, the Shelf Wards' grille lifts, the Throatway irises - run on sap
pressure. Two banks of crowned women row bone oars through flesh gaskets into a central keel where a crankshaft drives
bulbous sap pumps, a membrane drum booming the stroke in time with the Lung's rhythm, amber sap surging in clear pipes
overhead. They row in the dark to hold their own prison shut - and when they slow, the doors go slack.

## Where and how

* **Place:** deck 3 (the Engine Deck): the Galley Hall (about 16x7, a hull turned inside out); the sap main leaves it
  for every deck.
* **Places and pose:** 8, working at a station (seated rowing on bone benches in two rows facing aft, hands on the oar
  in soft loops).
* **Tended by:** Keepers (crowned gangs), Wrights (valve, crank), Sentinels (answer slack doors), the Cantor (staffs it
  when the alarm is high: the doors must hold).

## What it never does

Crowned like the wheel; the stroke paced to her energy - at energy 0.08 she slumps and the oar unships itself; an
uncoupled crank is never pulled; the shift ends at strain 0.55; soft loops.

## The row

| | |
|---|---|
| block | 509 `hdev_galley` "Galley", stool, light 4 |
| decks, halls | 3: `galley_hall` |
| tier | A |
| places | 8, pose `galley` |
| release | "Slip the loops" |
| power | 0.005 a place at work, let go fourth when a deck runs short |
| makes a game hour | sap 0.055, heat 0.04 |
| uses a game hour | crowns 0 |
| wanted most by | the labor doctrine |

How the rates are read: a rower; the crown she wears is lent, not used up.

The tile's state (`tile.st`), each key with the least change worth a push (0: any change):

| key | step | what it says |
|---|---|---|
| `sr` | 1 | strokes a minute |
| `sap` | 0.05 | the sap's pressure, 0..1 |
| `ship` | 0 | oars shipped (8 bits) |
| `cpl` | 0 | the crank coupled |
| `rel` | 0.25 | the relief valve, 0..1 |

Its files: `sentient/hollow/kspec/galley.py`, `sentient/hollow/dev_galley.py`, `sentient/hollow/klines/galley.py`,
`web/js/hollow/kind_galley.js`, `web/js/hollow/pose_galley.js`, `tests/kinds/galley.py`. The design: plan.md WP-D1.5,
controls.md 4.3.3, client_arch.md 6.25, integration.md 2.1-2.3 (docs/factory-design/design/).
