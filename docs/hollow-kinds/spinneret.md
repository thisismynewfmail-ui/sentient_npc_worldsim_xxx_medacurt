# Clot Spinneret (`spinneret`)

Status: planned, wave D4 (WP-D4.2). Its row (`sentient/hollow/kspec/spinneret.py`) is a stub with `live=False`: no hive
builds one, and its modules hold only the bones every kind starts from. The package that builds the kind replaces this
page with how it works.

The Hollow call it Thyssa-Kael, "the binding thread".

## What it is

Two great spindles whirl in a frame of bone, spinning a thread of clot-silk out of her blood; what they do not need goes
back to her. Wrights mend the hive's machines and walls with it.

Every repair the factory makes costs silk. A tall frame of bone like a spinning wheel: two great chitin spindles whirl
with flyers orbiting at the spars' ends while her platelet-rich plasma, set by a dripping gland's broth of ichor, is
spun into pink-gold fibrin thread that visibly tightens as it sets - clot-silk. Wrights spend it on faulted and broken
devices, breached walls and torn tubes; the Arbour dresses wounds with it. The whirr covers low voices: the facing rows
are the hive's best place to plan an escape, and the plan spreads.

## Where and how

* **Place:** deck 2 (the Sanguine Works): the Mill Gallery off the Sanguine Hall: two facing rows of four to six under a
  low ribbed arch.
* **It may also grow** in an empty alcove of the lower decks (`ring_alcove_*`, `root_alcove_*`) when the hive gives
  itself a new machine.
* **Places and pose:** 1, standing (back to a curved resin board, arms low and a little out on bone spars, lines in the
  inner elbows).
* **Tended by:** Wrights (its users: re-thread, regrow, take bobbins), Drones (bobbins to the Wrights' rack), Keepers.

## What it never does

Draw-and-return; a 200 ml circuit rinsed back on any stop; it stops at a platelet floor so her own clotting stays safe,
at any open bleed, at blood loss 0.1 or consciousness 0.7.

## The row

| | |
|---|---|
| block | 576 `hdev_spinneret` "Clot Spinneret", carpet, light 4 |
| decks, halls | 2: `mill_gallery`, `sanguine` |
| tier | A |
| places | 1, pose `spinneret` |
| release | "Release the spars" |
| power | 0.01 a place at work, let go third when a deck runs short |
| makes a game hour | clotsilk 0.667 |
| uses a game hour | ichor 13.3 |
| holds | adds room for clotsilk 8; a tray of clotsilk 6 |
| wanted most by | the harvest doctrine |

How the rates are read: a bobbin takes 20 ml of ichor.

The tile's state (`tile.st`), each key with the least change worth a push (0: any change):

| key | step | what it says |
|---|---|---|
| `sp` | 0.1 | the spindles' speed, 0..1 |
| `bob` | 0.05 | the bobbin, 0..1 |
| `drip` | 0.1 | the gland, 0..1 |
| `ten` | 0.1 | the thread's tension, 0..1 |
| `seal` | 0 | the gland sealed |
| `snarl` | 0 | the spool snarled |
| `rk` | 0 | bobbins in the rack, 0..6 |
| `rest` | 0 | the spars lowered |
| `clue` | 0 | the gland's order |

Its files: `sentient/hollow/kspec/spinneret.py`, `sentient/hollow/dev_spinneret.py`,
`sentient/hollow/klines/spinneret.py`, `web/js/hollow/kind_spinneret.js`, `web/js/hollow/pose_spinneret.js`,
`tests/kinds/spinneret.py`. The design: plan.md WP-D4.2, controls.md 4.2.2, client_arch.md 6.14, integration.md 2.1-2.3
(docs/factory-design/design/).
