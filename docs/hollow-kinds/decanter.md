# Decanter (`decanter`)

Status: planned, wave D7 (package d7-decanter). Its row (`sentient/hollow/kspec/decanter.py`) is a stub with
`live=False`: no hive builds one, and its modules hold only the bones every kind starts from. The package that builds
the kind replaces this page with how it works.

The Hollow call it Morauhl-Ulm, "the wheel of stopped glass".

## What it is

A wheel of twenty-four flasks turning slowly in a frame of black bone, square-shouldered and ribbed. Nozzles fill them
from the mains with haem, ichor, serum and gel, and a claw presses each stopper home and hangs the day on its neck. What
is bottled does not spoil, and a ward can live on it when its main fails.

It fills haem, ichor, serum and gel from the mains into flasks for the racks. What is bottled does not spoil (20 % on
that fluid's cap), and the halls of care are served from flasks when their main fails.

## Where and how

* **Place:** the Marshalling Yard and the Gut Annex (deck 3), the Sanguine Hall (deck 2): 3 in a medium hive.
* **It may also grow:** a hive that needs what it does builds itself one more in a slot left for it.
* **Places and pose:** none (a fixture; it holds nobody).
* **Tended by:** Wrights (valves, nozzles), Drones (flasks to the racks), Keepers (flasks for a ward).

## What it never does

It touches nobody: a warm-body stop halts every moving part within 1.2 m of a person - the visitor, a captive, one of
the Hollow - and visibly: the parts flinch back. Its flasks are flasks: square shoulders, stoppers, ribs of bone round
them.

## The row

| | |
|---|---|
| block | 997 `hdev_decanter` "Decanter", cube, light 5 |
| decks, halls | 2, 3: `yard`, `sanguine`, `gut_annex` |
| tier | B |
| places | none: a fixture |
| power | 0.004 idle, let go third when a deck runs short |
| makes a game hour | nothing |
| uses a game hour | nothing |
| holds | a tray of haem 6, ichor 6, serum 6, gel 6 |

How the rates are read: its pumps; what it bottles is moved, never used up, and the tray is its wheel of 24 flasks.

The tile's state (`tile.st`), each key with the least change worth a push (0: any change):

| key | step | what it says |
|---|---|---|
| `a` | 0 | the wheel's place, 0..23 |
| `lvl` | 0.05 | [haem, ichor, serum, gel]: how full its flasks are, 0..1 |
| `fill` | 0 | the valve that runs, -1 or 0..3 |
| `seal` | 0 | flasks sealed (24 bits) |
| `vlv` | 0 | valves shut (4 bits) |
| `aside` | 0 | flasks set aside for a hall (24 bits) |

Its files: `sentient/hollow/kspec/decanter.py`, `sentient/hollow/dev_decanter.py`, `web/js/hollow/kind_decanter.js`,
`tests/kinds/decanter.py`. The design: the transport of the factory (transport.md), sections 5, 6 and 9.
