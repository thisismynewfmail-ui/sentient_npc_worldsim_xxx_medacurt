# Murmur Conduit (`murmur`)

Status: planned, wave D5 (WP-D5.3). Its row (`sentient/hollow/kspec/murmur.py`) is a stub with `live=False`: no hive
builds one, and its modules hold only the bones every kind starts from. The package that builds the kind replaces this
page with how it works.

The Hollow call it Arehhl-Iru, "the soft throat".

## What it is

A narrow alcove with a cowl of ribbed membrane, open at the face, and a horn of bone before her mouth. The words she
speaks into it run through veins in the walls to quiet the halls - the hive's script, or whatever she slips into it.

Panic is waste: a frightened donor draws poorly, a frightened voice breaks the chord, a frightened pacer stutters, a
frightened ward knocks. Frightened women calm to a calm woman's voice, never to the Hollow's. A soother sits in a narrow
alcove in a speaking cowl of thin ribbed membrane open at her face, a bone horn before her mouth, and repeats soft words
from the hive's script; the veins carry her voice into the halls. What she says is hers: the script, or hope slipped
into it - a name, a rumour of a rescuer, where the lock is - and the hive notices only that the halls do not calm as
they should. Her kindness to the frightened is what the hive harvests; her courage is what it cannot.

## Where and how

* **Place:** deck 2 (the Sanguine Works): the Choir Crown: an alcove off the Cantor's dais; speaking-veins run along the
  walls to the holding halls of every deck (the Shelf Wards, the pens, the Sanguine Hall, the labour halls).
* **It may also grow** in an empty alcove of the lower decks (`ring_alcove_*`, `root_alcove_*`) when the hive gives
  itself a new machine.
* **Places and pose:** 1, seated (in the alcove, a speaking cowl open at the face, wrists resting in soft cuffs).
* **Tended by:** Keepers; the Cantor (reads calm; replaces a soother whose halls stay restless).

## What it never does

Voice only, nothing on the body; sessions at most 3 game hours (a hoarseness floor); she may stay silent (the Cantor
only replaces her); the player never speaks through it.

## The row

| | |
|---|---|
| block | 584 `hdev_murmur` "Murmur Conduit", stool, light 3 |
| decks, halls | 2: `choir_crown` |
| tier | C |
| places | 1, pose `murmur` |
| release | "Open the cuffs" |
| power | 0.005 a place at work, let go first when a deck runs short |
| makes a game hour | calm 0.4 |
| uses a game hour | nothing |
| wanted most by | the choir doctrine |

How the rates are read: each deck its veins reach.

The tile's state (`tile.st`), each key with the least change worth a push (0: any change):

| key | step | what it says |
|---|---|---|
| `ph` | 0 | phrases (a counter) |
| `hope` | 0.25 | hope slipped into it, 0..1 |
| `cut` | 0 | veins cut (3 bits: decks 1-3) |

Its files: `sentient/hollow/kspec/murmur.py`, `sentient/hollow/dev_murmur.py`, `sentient/hollow/klines/murmur.py`,
`web/js/hollow/kind_murmur.js`, `web/js/hollow/pose_murmur.js`, `tests/kinds/murmur.py`. The design: plan.md WP-D5.3,
controls.md 4.2.10, client_arch.md 6.22, integration.md 2.1-2.3 (docs/factory-design/design/).
