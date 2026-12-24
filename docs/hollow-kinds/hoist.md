# Marrow Hoist (`hoist`)

Status: planned, wave D7 (package d7-hoist). Its row (`sentient/hollow/kspec/hoist.py`) is a stub with `live=False`: no
hive builds one, and its modules hold only the bones every kind starts from. The package that builds the kind replaces
this page with how it works.

The Hollow call it Ouraeth-Kael, "the marrow that climbs".

## What it is

A chain as thick as an arm, running over toothed wheels of bone up a shaft through three decks. Buckets of black chitin
climb on it, a crate in each, and a counterweight slides down past them: the hive's second way up. On the wall beside it
somebody scratched a mark for every bucket, as high as she could reach.

It lifts the bulk crates from the Marshalling Yard to the Fold, a crate every few seconds, for as long as the line shaft
turns. The care goods - haem, serum, medicine, gel, clot-silk - ride the goods capsules on air, and so does everything
else while the hoist stands: either way can fail and the factory goes on; without both, Drones carry on the stairs.

## Where and how

* **Place:** deck 3, the Marshalling Yard (1): its foot against the west wall, its chain up through the ceiling to the
  Vault Hall on deck 1.
* **Places and pose:** none (a fixture; it holds nobody).
* **Tended by:** Drones (crates in and out), Wrights (chain, pawl, brake).

## What it never does

It touches nobody: a warm-body stop halts every moving part within 1.2 m of a person - the visitor, a captive, one of
the Hollow - and visibly: the parts flinch back. Its buckets carry crates and nothing alive.

## The row

| | |
|---|---|
| block | 598 `hdev_hoist` "Marrow Hoist", cube, light 4 |
| decks, halls | 3: `yard` |
| tier | B |
| places | none: a fixture |
| power | 0.003 idle, let go third when a deck runs short; it works without |
| makes a game hour | nothing |
| uses a game hour | torque 0.3 |

How the rates are read: it hangs on the line shaft and lifts while torque stands at 0.3; the power is its load cell's
and its lamps'.

The tile's state (`tile.st`), each key with the least change worth a push (0: any change):

| key | step | what it says |
|---|---|---|
| `v` | 0.05 | the chain's speed (m/s) |
| `n` | 0 | buckets with a crate in them |
| `ld` | 0.1 | the load cell, 0..1 |
| `brk` | 0 | the brake on |
| `pawl` | 0 | the pawl down: nothing runs back |
| `cw` | 0.1 | the counterweight, 0..1 |

Its files: `sentient/hollow/kspec/hoist.py`, `sentient/hollow/dev_hoist.py`, `web/js/hollow/kind_hoist.js`,
`tests/kinds/hoist.py`. The design: the transport of the factory (transport.md), sections 3.6, 5, 6 and 9.
