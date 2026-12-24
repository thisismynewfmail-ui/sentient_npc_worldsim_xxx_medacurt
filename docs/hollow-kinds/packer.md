# Packer (`packer`)

Status: planned, wave D7 (package d7-packer). Its row (`sentient/hollow/kspec/packer.py`) is a stub with `live=False`:
no hive builds one, and its modules hold only the bones every kind starts from. The package that builds the kind
replaces this page with how it works.

The Hollow call it Zhoukaer-Rau, "the walker under load".

## What it is

A walking rack on six legs, without a head, its ribs closed round a stack of crates. It goes where no rail does, at the
pace of someone tired, and the floor is worn into its road. Its lamp burns on a cell of its own: when the ways stand
still, it still walks.

It carries crates to the places no rail reaches - the Transport Racks, the pens, a waiting ship - on its lane round the
Long Throat, and it carries for the Drones when a way stands. Its crib is in the Marshalling Yard.

## Where and how

* **Place:** deck 3: its crib in the Marshalling Yard, its lane round the Long Throat (2 in a medium hive).
* **Places and pose:** none (a fixture; it holds nobody).
* **Tended by:** Drones (load and unload), Wrights (joints, a fresh cell).

## What it never does

It touches nobody: a warm-body stop halts every moving part within 1.2 m of a person - the visitor, a captive, one of
the Hollow - and visibly: the parts flinch back. It carries crates and nothing alive, and it gives way to anyone in its
lane.

## The row

| | |
|---|---|
| block | 999 `hdev_packer` "Packer", cube, light 5 |
| decks, halls | 3: `yard` |
| tier | B |
| places | none: a fixture |
| power | draws none |
| makes a game hour | nothing |
| uses a game hour | lumen 0.02 |

How the rates are read: a cell of its own every fifty game hours: it walks when the decks are dark.

The tile's state (`tile.st`), each key with the least change worth a push (0: any change):

| key | step | what it says |
|---|---|---|
| `s` | 0.5 | metres along its road |
| `v` | 0.1 | its pace (m/s) |
| `ld` | 0 | crates on it, 0..4 |
| `cell` | 0.1 | its cell's charge, 0..1 |
| `dir` | 0 | which way round, -1 or 1 |
| `wait` | 0 | told to stop |

Its files: `sentient/hollow/kspec/packer.py`, `sentient/hollow/dev_packer.py`, `web/js/hollow/kind_packer.js`,
`tests/kinds/packer.py`. The design: the transport of the factory (transport.md), sections 4, 5, 6 and 9.
