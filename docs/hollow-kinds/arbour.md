# Mending Arbour (`arbour`)

Status: planned, wave D2 (WP-D2.5). Its row (`sentient/hollow/kspec/arbour.py`) is a stub with `live=False`: no hive
builds one, and its modules hold only the bones every kind starts from. The package that builds the kind replaces this
page with how it works.

The Hollow call it Thovaul-Ulm, "the knitting lattice".

## What it is

An arbour grown from a ribcage over a sloped board. Its jointed fingers of bone set a broken limb, close a splint of
amber resin round it and dress wounds in clot-silk, while a captive with healing hands stands by to help.

A broken arm cannot work a loom. The cocoons' leached bones break, recaptured women come in hurt, stock falls in the
halls. An arbour grown from a ribcage arches over a sloped board; from it hang five or six jointed fingers of bone on
tendons - a surgeon's hands made of finger-bones - that set a break and close an external splint cage of glowing amber
callus-resin (geode dust set with ichor), dress wounds with clot-silk and stolen bandages, and feed the bone. At its
side a captive with healing skill stands at the board: the lattice watches her hands, her care mends faster, and the
hive learns medicine - the one place where one captive tends another. It closes the Lithic Cocoon's loop (the cocoon
leaches bone; its geodes mend it) and returns broken workers to the halls: gentle machine hands mending a woman so she
can be used again.

## Where and how

* **Place:** deck 2 (the Sanguine Works): the Recovery Wing, the Mending Row (alcoves along a ward).
* **It may also grow** in an empty alcove of the lower decks (`ring_alcove_*`, `root_alcove_*`) when the hive gives
  itself a new machine.
* **Places and pose:** 2, reclined (the patient on a sloped board, head raised 20 degrees, the injured limb in the
  cage); working at a station (the healer, standing at the board).
* **Tended by:** Keepers (bring the injured), Wrights (resin), Drones (dressings from the vaults), the Cantor (routes
  healers).

## What it never does

External splints and dressings only - nothing cuts, nothing is set into the body; limbs only, never the chest or hips
(ribs get rest and back support); sedation never above 0.3; cage pressure capped; the healer's place can only heal.

## The row

| | |
|---|---|
| block | 503 `hdev_arbour` "Mending Arbour", carpet, light 5 |
| decks, halls | 2: `recovery` |
| tier | A |
| places | 2, pose `arbour`, `healer`; not counted as room for captives |
| release | "Open the cage" |
| power | 0.005 a place at work, let go last (care) when a deck runs short |
| makes a game hour | medicine 0.02 |
| uses a game hour | geodes 1, clotsilk 1, ichor 10, medicine 1; heat 0.01 |
| holds | a tray of medicine 2, clotsilk 4 |

How the rates are read: medicine learned with a healer at the board; geodes a fracture, clot-silk a dressing, ichor a
cast, medicine an injury.

The tile's state (`tile.st`), each key with the least change worth a push (0: any change):

| key | step | what it says |
|---|---|---|
| `lim` | 0 | the limb in the cage, 0..4 |
| `knit` | 0.05 | the knitting, 0..1 |
| `cg` | 0.25 | the cage closed, 0..1 |
| `fing` | 0.25 | the fingers at work, 0..1 |
| `clue` | 0 | the fingers' order |

Its files: `sentient/hollow/kspec/arbour.py`, `sentient/hollow/dev_arbour.py`, `sentient/hollow/klines/arbour.py`,
`web/js/hollow/kind_arbour.js`, `web/js/hollow/pose_arbour.js`, `tests/kinds/arbour.py`. The design: plan.md WP-D2.5,
controls.md 4.2.7, client_arch.md 6.19, integration.md 2.1-2.3 (docs/factory-design/design/).
