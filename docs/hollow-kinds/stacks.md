# Ossuary Stacks (`stacks`)

Status: planned, wave D7 (package d7-stacks). Its row (`sentient/hollow/kspec/stacks.py`) is a stub with `live=False`:
no hive builds one, and its modules hold only the bones every kind starts from. The package that builds the kind
replaces this page with how it works.

The Hollow call it Azoureth-Oss, "the wall that keeps".

## What it is

A wall of bays built out of ribcages laid open, every rib a shelf. A stacker climbs it and lays up plates, silk, stone
and salt; and in the low bays, each under its tag, lie the bags, letters and instruments of the people who were taken.
The hive keeps a list of whose. The list is always right.

Every one that is built lets the hive keep more of its solid stocks (15 % on their caps), and keeps the things of the
people it took in bays of their own, by owner: whole, clean, tagged. Someone who looks along the tags finds whose a
violin was, and can carry it back to her.

## Where and how

* **Place:** deck 3, the Marshalling Yard: along the south wall, in a large hive along the north wall too (4 in a medium
  one).
* **It may also grow:** a hive that needs what it does builds itself one more in a slot left for it.
* **Places and pose:** none (a fixture; it holds nobody).
* **Tended by:** Drones (what comes and goes), Wrights (the stacker).

## What it never does

It touches nobody: a warm-body stop halts every moving part within 1.2 m of a person - the visitor, a captive, one of
the Hollow - and visibly: the parts flinch back. What was somebody's lies in a bay of its own, whole and under her tag,
never in a heap with the rest, and it is never the clothes off anyone's back.

## The row

| | |
|---|---|
| block | 996 `hdev_stacks` "Ossuary Stacks", cube, light 3 |
| decks, halls | 3: `yard` |
| tier | B |
| places | none: a fixture |
| power | 0.002 idle, let go second when a deck runs short; it works without |
| makes a game hour | nothing |
| uses a game hour | torque 0.3 |

How the rates are read: the stacker needs torque 0.3; what lies in the bays needs nothing.

The tile's state (`tile.st`), each key with the least change worth a push (0: any change):

| key | step | what it says |
|---|---|---|
| `full` | 0.05 | bays full, 0..1 |
| `cx` | 0.05 | the stacker along the wall, 0..1 |
| `cy` | 0.05 | its height, 0..1 |
| `own` | 0 | bays that hold a person's things |
| `out` | 0 | the bay drawn out, -1 or its number |
| `q` | 0 | moves waiting |

Its files: `sentient/hollow/kspec/stacks.py`, `sentient/hollow/dev_stacks.py`, `web/js/hollow/kind_stacks.js`,
`tests/kinds/stacks.py`. The design: the transport of the factory (transport.md), sections 5, 6 and 9.
