# Husk Press (`press`)

Status: planned, wave D7 (package d7-press). Its row (`sentient/hollow/kspec/press.py`) is a stub with `live=False`: no
hive builds one, and its modules hold only the bones every kind starts from. The package that builds the kind replaces
this page with how it works.

The Hollow call it Vouraek-Seth, "one blow, one breath".

## What it is

Two jaws of black bone under a hanging weight, and a die between them. Once a breath the weight comes down, slowly, and
a husk of warm resin is a plate. It keeps time with the Lung, and the floor keeps time with it. Now and then a plate
comes out with the print of a hand in it. It is used like the others.

It presses resin and spoiled plates into new plates and into the racks' cassettes, one slow blow a breath of the Lung:
0.3 of resin gives 0.2 of plates a game hour. When the Lung falters, so does it.

## Where and how

* **Place:** deck 3, the Loom Hall or the Wrights' Studio (1).
* **Places and pose:** none (a fixture; it holds nobody).
* **Tended by:** Wrights (the die), Drones (husks in, plates out).

## What it never does

It touches nobody: a warm-body stop halts every moving part within 1.2 m of a person - the visitor, a captive, one of
the Hollow - and visibly: the parts flinch back. The weight never falls: it is let down, and a hand near the die holds
it up.

## The row

| | |
|---|---|
| block | 1000 `hdev_press` "Husk Press", cube, light 4 |
| decks, halls | 3: `loom_hall`, `wright_studio` |
| tier | B |
| places | none: a fixture |
| power | 0.002 idle, let go second when a deck runs short; it works without |
| makes a game hour | plates 0.2 |
| uses a game hour | resin 0.3, torque 0.3 |
| holds | a tray of plates 4 |
| its rate moves with | rhythm |

How the rates are read: one slow blow a breath of the Lung.

The tile's state (`tile.st`), each key with the least change worth a push (0: any change):

| key | step | what it says |
|---|---|---|
| `ph` | 0.05 | the stroke, 0 the weight up .. 1 down |
| `pr` | 0.1 | the pressure, 0..1 |
| `n` | 0 | blows (a counter) |
| `die` | 0 | the die: 0 plates, 1 cassettes |
| `hard` | 0 | something hard in the die |
| `hop` | 0.1 | resin in the hopper, 0..1 |

Its files: `sentient/hollow/kspec/press.py`, `sentient/hollow/dev_press.py`, `web/js/hollow/kind_press.js`,
`tests/kinds/press.py`. The design: the transport of the factory (transport.md), sections 6 and 9.
