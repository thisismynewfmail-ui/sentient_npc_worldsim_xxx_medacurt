# Sorting Crown (`sorter`)

Status: planned, wave D7 (package d7-sorter). Its row (`sentient/hollow/kspec/sorter.py`) is a stub with `live=False`:
no hive builds one, and its modules hold only the bones every kind starts from. The package that builds the kind
replaces this page with how it works.

The Hollow call it Ithaersk-Varr, "the crown that sorts".

## What it is

Thirty arms round a turning crown, bone to the wrist and black wire beyond it, taking the vessels from the racks that
come in and hanging them on the racks that leave. Fifteen pairs, and they still work in pairs. With the hive's nerve
behind them they are never wrong; without, goods go to the wrong hall, and nobody notices.

The knot of every way in the Marshalling Yard: racks come in on one side of it and leave on the other, and its limbs
carry the vessels across. While the nerve line stands well it sorts right. Under 0.3 it errs, and goods come late or to
the wrong hall.

## Where and how

* **Place:** deck 3, the middle of the Marshalling Yard's floor (1).
* **Places and pose:** none (a fixture; it holds nobody).
* **Tended by:** Wrights (its limbs), the Cantor (which goods go first).

## What it never does

It touches nobody: a warm-body stop halts every moving part within 1.2 m of a person - the visitor, a captive, one of
the Hollow - and visibly: the parts flinch back. Its hands take what hangs on a rack, never who stands beside it.

## The row

| | |
|---|---|
| block | 998 `hdev_sorter` "Sorting Crown", cube, light 6 |
| decks, halls | 3: `yard` |
| tier | B |
| places | none: a fixture |
| power | 0.004 idle, let go second when a deck runs short |
| makes a game hour | nothing |
| uses a game hour | torque 0.3, nerve 0.3 |

How the rates are read: under nerve 0.3 it sorts wrong, under torque 0.3 it stands.

The tile's state (`tile.st`), each key with the least change worth a push (0: any change):

| key | step | what it says |
|---|---|---|
| `v` | 0.05 | the crown's turning, 0..1 |
| `act` | 0 | limbs at work (30 bits) |
| `n` | 0 | vessels sorted (a counter) |
| `err` | 0 | vessels sent wrong (a counter) |
| `care` | 0 | care goods first |
| `mix` | 0 | confused |

Its files: `sentient/hollow/kspec/sorter.py`, `sentient/hollow/dev_sorter.py`, `web/js/hollow/kind_sorter.js`,
`tests/kinds/sorter.py`. The design: the transport of the factory (transport.md), sections 5, 6 and 9.
