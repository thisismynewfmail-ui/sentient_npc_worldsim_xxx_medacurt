# Reacher (`reacher`)

Status: planned, wave D7 (package d7-reacher). Its row (`sentient/hollow/kspec/reacher.py`) is a stub with `live=False`:
no hive builds one, and its modules hold only the bones every kind starts from. The package that builds the kind
replaces this page with how it works.

The Hollow call it Khaerak-Venn, "the hand above the hall".

## What it is

A girder of fused ribs riding on rails under the vault, a trolley along it, and a grab on a sinew below. It takes
cassettes off the racks, lays them into the stacks and loads the harrow-ships. One lens watches what it carries. It has
learned how hard it may close, and it flinches back from anyone who stands beneath.

One works over the Marshalling Yard, one over the Loom Hall, one over the Flight Works. It is the arm between the racks,
the stacks and the ships: how fast the stacks give and take is its doing, and a raid whose ship it loaded leaves better
supplied.

## Where and how

* **Place:** the Marshalling Yard and the Loom Hall (deck 3), the Flight Works (deck 1): 3 in a medium hive, each girder
  under its hall's vault.
* **Places and pose:** none (a fixture; it holds nobody).
* **Tended by:** Wrights (rails and sinew); the Cantor's orders.

## What it never does

It touches nobody: a warm-body stop halts every moving part within 1.2 m of a person - the visitor, a captive, one of
the Hollow - and visibly: the parts flinch back. Its grab closes on what was laid down for it, never on somebody.

## The row

| | |
|---|---|
| block | 599 `hdev_reacher` "Reacher", cube, light 4 |
| decks, halls | 1, 3: `yard`, `loom_hall`, `flight_works` |
| tier | B |
| places | none: a fixture |
| power | 0.004 idle, let go second when a deck runs short |
| makes a game hour | nothing |
| uses a game hour | torque 0.3 |

How the rates are read: the girder and the grab run on torque 0.3 and power.

The tile's state (`tile.st`), each key with the least change worth a push (0: any change):

| key | step | what it says |
|---|---|---|
| `gx` | 0.05 | the girder along the hall, 0..1 |
| `gz` | 0.05 | the trolley across it, 0..1 |
| `gy` | 0.05 | the grab's depth, 0..1 |
| `grip` | 0 | the grab closed |
| `ld` | 0 | what hangs in it (0 nothing) |
| `q` | 0 | orders waiting |

Its files: `sentient/hollow/kspec/reacher.py`, `sentient/hollow/dev_reacher.py`, `web/js/hollow/kind_reacher.js`,
`tests/kinds/reacher.py`. The design: the transport of the factory (transport.md), sections 5, 6 and 9.
