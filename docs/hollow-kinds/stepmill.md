# Endless Stair (`stepmill`)

Status: planned, wave D1 (WP-D1.4). Its row (`sentient/hollow/kspec/stepmill.py`) is a stub with `live=False`: no hive
builds one, and its modules hold only the bones every kind starts from. The package that builds the kind replaces this
page with how it works.

The Hollow call it Voira-Esk, "the climb without end".

## What it is

A long drum of paddle-steps in six narrow stalls, climbed by crowned women who hear but cannot see each other. Its axle
is the hive's line shaft: when they stop, every belt in the factory stops.

The prison treadwheel made Hollow. A long horizontal drum of paddle-steps turns as crowned women climb it in narrow
partitioned stalls - they hear but cannot see each other - hands on a bone rail; its axle is the factory's line shaft,
rising through the column to every deck: it turns the belts that carry goods to the gullets, the Grading Carousel's
wheel, the Drover's boom, the Lavage floor and the Spark Gallery's belt. When the climbers stop, the factory's
mechanical motion stops with them, and a cascade begins (the Cantor pulls rowers to the stair and the doors go slack).

## Where and how

* **Place:** deck 3 (the Engine Deck): the Mill Hall at the foot of the line shaft, which rises through the Vital Column
  to every deck.
* **Places and pose:** 6, walking (climbing in place on the paddle-steps in a stall, hands on the rail in soft loops).
* **Tended by:** Keepers (crowned gangs), Wrights (unjam - hive-only), the Cantor.

## What it never does

Crowned like the wheel and the loom; the pace held to her energy (her stall stops at the energy floor); a jam brakes
smoothly so nobody stumbles; the shift ends at strain 0.55; fed (the vine, the Orchard) and slept (the Somnarium) by the
vital floor.

## The row

| | |
|---|---|
| block | 586 `hdev_stepmill` "Endless Stair", cube, light 4 |
| decks, halls | 3: `mill_hall` |
| tier | A |
| places | 6, pose `stepmill` |
| release | "Open the stall" |
| power | 0.005 a place at work, let go fourth when a deck runs short |
| makes a game hour | torque 0.15, heat 0.04 |
| uses a game hour | crowns 0 |
| wanted most by | the labor doctrine |

How the rates are read: a climber; the crown she wears is lent, not used up.

The tile's state (`tile.st`), each key with the least change worth a push (0: any change):

| key | step | what it says |
|---|---|---|
| `w` | 0.05 | the drum's speed (rad/s) |
| `jam` | 0 | the drum jammed |
| `stall` | 0 | stalls stopped (6 bits) |
| `n` | 0 | climbers, 0..6 |

Its files: `sentient/hollow/kspec/stepmill.py`, `sentient/hollow/dev_stepmill.py`, `sentient/hollow/klines/stepmill.py`,
`web/js/hollow/kind_stepmill.js`, `web/js/hollow/pose_stepmill.js`, `tests/kinds/stepmill.py`. The design: plan.md
WP-D1.4, controls.md 4.3.2, client_arch.md 6.24, integration.md 2.1-2.3 (docs/factory-design/design/).
