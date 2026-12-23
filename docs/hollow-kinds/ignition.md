# Spark Gallery (`ignition`)

Status: planned, wave D5 (WP-D5.5). Its row (`sentient/hollow/kspec/ignition.py`) is a stub with `live=False`: no hive
builds one, and its modules hold only the bones every kind starts from. The package that builds the kind replaces this
page with how it works.

The Hollow call it Azaesh-Kael, "the raised field".

## What it is

Four pedestals of resin round a spire of bone and glass, a globe at each. A belt hums through the columns and the charge
gathers on whoever stands there; the bolt goes up the spire, never through her, and lights a harrow-ship's drive.

A lumen factory needs one great spark, twice over: to ignite a harrow-ship's drive at launch, and to black-start the
coils after a power failure. Four women stand on insulated resin pedestals with their hands on waist-high glass globes
while a pale resin belt, turned by the line shaft, loops humming through the columns; the charge builds on them, their
hair lifts strand by strand, sparks crawl to the glass and corona creeps along the chitin horns, and at the arc a bolt
climbs the bone-and-glass spire into the pad. They learn that their own bodies light the raids. A calm woman holds
charge best, and the gallery's air is kept dry and warm.

## Where and how

* **Place:** deck 1 (the Fold): the Flight Works: the Ignition Ring directly under the harrow pad, its twisted spire
  rising through a lined shaft into the pad's underside.
* **Places and pose:** 4, standing (on a round pedestal, both hands resting on the globe under soft straps).
* **Tended by:** Pilots (launch), Wrights (belt, black start), Keepers.

## What it never does

The charge discharges only through the spire and the ground rods, never through a person - a tingle at most; at most one
discharge every 90 s and none while any of them is above heart rate 130; at the arc they flinch at the crack and the
light, nothing more; the arc's light ramps (no flash).

## The row

| | |
|---|---|
| block | 495 `hdev_ignition` "Spark Gallery", stool, light 5 |
| decks, halls | 1: `flight_works` |
| tier | A |
| places | 4, pose `ignition` |
| release | "Lift the straps" |
| power | 0.01 a place at work, let go second when a deck runs short |
| makes a game hour | charge 0.125 |
| uses a game hour | torque 0.3 |
| wanted most by | the transport doctrine |

How the rates are read: a woman on a pedestal, times how calm she is; the belt needs torque 0.3.

The tile's state (`tile.st`), each key with the least change worth a push (0: any change):

| key | step | what it says |
|---|---|---|
| `ch` | 0.02 | the spire's charge, 0..1 |
| `bs` | 0.1 | the belt's speed, 0..1 |
| `gnd` | 0 | pedestals grounded (4 bits) |
| `slip` | 0 | the belt slipping |
| `bleed` | 0 | the charge bled |

Its files: `sentient/hollow/kspec/ignition.py`, `sentient/hollow/dev_ignition.py`, `sentient/hollow/klines/ignition.py`,
`web/js/hollow/kind_ignition.js`, `web/js/hollow/pose_ignition.js`, `tests/kinds/ignition.py`. The design: plan.md
WP-D5.5, controls.md 4.1.11, client_arch.md 6.11, integration.md 2.1-2.3 (docs/factory-design/design/).
