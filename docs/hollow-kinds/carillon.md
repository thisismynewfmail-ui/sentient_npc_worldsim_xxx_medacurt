# Calling Carillon (`carillon`)

Status: planned, wave D3 (WP-D3.4). Its row (`sentient/hollow/kspec/carillon.py`) is a stub with `live=False`: no hive
builds one, and its modules hold only the bones every kind starts from. The package that builds the kind replaces this
page with how it works.

The Hollow call it Vesirn-Ohm, "the bells that move them".

## What it is

A peal of bone tubes on a ring of vertebrae, struck from a pinned drum. Each pattern was taught in the Hush Cradles;
those who learned it too well get up and walk where it calls.

The herd moves at bells. A peal of 12-16 hollow bone tubes hangs from a ring of vertebrae; a knuckled chitin striker
sweeps round the ring like a clock hand, played by a pinned score-drum. Each pattern - to the troughs, to the arches, to
the ring, to the station, to sleep, to work, stillness - was taught to the hushed while they lay in the Hush Cradles; a
loose captive with hush 0.35 or more who knows the pattern (an open grille on a round, a pen door, a hall) walks there
herself, slow and dazed, on the portal graph. Rounds and shift changes happen without a Keeper's hand: the most chilling
sight in the Catacomb. Humming over the bells is learned coping that unconditions her, one woman's humming spreads along
a tier, and a friend's voice or the Murmur's slipped hope breaks the pairing.

## Where and how

* **Place:** deck 1 (the Fold): the Bell-Well between the Shelf Ward galleries: a round light-well 5x5 and 9 high with a
  railed balcony at its rim (muffled through the decks).
* **Places and pose:** none (a fixture; its effect is the called walk: walking).
* **Tended by:** the Cantor (schedules calls), Keepers (receive the walkers), Wrights (free the striker, tune the
  tubes).

## What it never does

No pull at all under hush 0.35; resisting costs her nothing (humming only lowers hush); never sends anyone along an
unsafe path; hush and the learned calls fade after release (to nothing within a few game days); the player can stop its
calls but never play one.

## The row

| | |
|---|---|
| block | 489 `hdev_carillon` "Calling Carillon", cube, light 4 |
| decks, halls | 1: `bell_well` |
| tier | B |
| places | none: a fixture |
| power | 0.005 idle, let go second when a deck runs short |
| makes a game hour | nothing |
| uses a game hour | sap 0.002 |

How the rates are read: a grille opened by a call.

The tile's state (`tile.st`), each key with the least change worth a push (0: any change):

| key | step | what it says |
|---|---|---|
| `wedge` | 0 | the striker wedged |
| `muf` | 0 | tubes muffled (16 bits) |
| `scr` | 0 | the drum scrambled |
| `call` | 0 | calls (a counter) |
| `clue` | 0 | the pins' places |

Its files: `sentient/hollow/kspec/carillon.py`, `sentient/hollow/dev_carillon.py`, `sentient/hollow/klines/carillon.py`,
`web/js/hollow/kind_carillon.js`, `tests/kinds/carillon.py`. The design: plan.md
WP-D3.4, controls.md 4.1.5, client_arch.md 6.5, integration.md 2.1-2.3 (docs/factory-design/design/).
