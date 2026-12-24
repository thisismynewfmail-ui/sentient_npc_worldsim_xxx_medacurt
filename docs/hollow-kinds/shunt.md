# Shunt (`shunt`)

Status: planned, wave D7 (package d7-shunt). Its row (`sentient/hollow/kspec/shunt.py`) is a stub with `live=False`: no
hive builds one, and its modules hold only the bones every kind starts from. The package that builds the kind replaces
this page with how it works.

The Hollow call it Eshourn-Tesh, "the hand on the ways".

## What it is

A waist-high post of vertebrae under the rail, fused, no two of them from the same back, its crown a fan of levers worn
bright. It halts its way, slows it, sets the points overhead, and lets a hook down that brings one rack to the hand. On
its face the whole way runs in small, rack by rack.

One stands beside every way. Its lever halts the way, slows it and lets it run again; the points overhead open one
branch and close the other; the hook lowers one rack to the hand, and what hangs on it can be taken, or something of
one's own put in its place and sent on to a ward. A way that stands is felt halls away: the trays behind it fill, the
machines before it run dry, and a Wright comes to see why.

## Where and how

* **Place:** one a way (about 8 in a medium hive), under its rail, in a hall it runs through; the master Shunt stands on
  the Marshalling Yard's gallery with every way on its board.
* **It may also grow:** a hive that needs what it does builds itself one more in a slot left for it.
* **Places and pose:** none (a fixture; it holds nobody).
* **Tended by:** Wrights (grease and points), Drones (racks brought down).

## What it never does

It touches nobody: a warm-body stop halts every moving part within 1.2 m of a person - the visitor, a captive, one of
the Hollow - and visibly: the parts flinch back. Its hook brings down goods, never a person's place: a litter is lowered
by its own step.

## The row

| | |
|---|---|
| block | 597 `hdev_shunt` "Shunt", cube, light 5 |
| decks, halls | 1, 2, 3: `vault_hall`, `flight_works`, `intake`, `hub`, `shelf_n`, `shelf_s`, `racks`, `throat_d2`, `sanguine`, `recovery`, `warm_gallery`, `root_hall`, `throat_d3`, `loom_hall`, `coil_hall`, `well_hall`, `galley_hall`, `yard` |
| tier | B |
| places | none: a fixture |
| power | 0.001 idle, let go fourth when a deck runs short; it works without |
| makes a game hour | nothing |
| uses a game hour | nothing |

How the rates are read: its lamps; the lever, the points and the hook are worked by hand.

The tile's state (`tile.st`), each key with the least change worth a push (0: any change):

| key | step | what it says |
|---|---|---|
| `lv` | 0 | the lever: 0 halt, 1 slow, 2 run |
| `pt` | 0 | the points: which branch is open |
| `hk` | 0.1 | the lowering hook, 0 up .. 1 at the hand |
| `v` | 0.1 | the way's speed (m/s) |
| `nx` | 0 | the slot of the next rack |
| `wdg` | 0 | the points wedged |

Its files: `sentient/hollow/kspec/shunt.py`, `sentient/hollow/dev_shunt.py`, `web/js/hollow/kind_shunt.js`,
`tests/kinds/shunt.py`. The design: the transport of the factory (transport.md), sections 3.7, 5, 6 and 9.
