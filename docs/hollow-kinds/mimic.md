# Mimic Glass (`mimic`)

Status: planned, wave D6 (WP-D6.2). Its row (`sentient/hollow/kspec/mimic.py`) is a stub with `live=False`: no hive
builds one, and its modules hold only the bones every kind starts from. The package that builds the kind replaces this
page with how it works.

The Hollow call it Zheisk-Esk, "the glass that learns faces".

## What it is

A tall oval of dark glass with a Mask seated behind it. It talks with her in her own town's words while a veil of
filaments, a hand's breadth from her face, records how a living face moves.

A grown face does not know how to move - it stares, blinks wrong, smiles late: the tell. She sits before a tall oval of
dark glass; behind it a Mask in its human face talks with her in her town's words (the Lexicon Well's), and a veil of
filaments a hand's breadth from her face records every movement - recognition, doubt, a held-back smile - into reels the
Masks wear. Through the glass the Mask's face mirrors hers half a second late, then less late. Her will is her weapon: a
blank face or deliberately wrong expressions spoil the reel and make a Mask slip in town.

## Where and how

* **Place:** deck 1 (the Fold): the Atelier of Faces, the glass booths along the Masks' corridor (each booth's back is a
  Mask's seat).
* **It may also grow** in an empty alcove of the lower decks (`ring_alcove_*`, `root_alcove_*`) when the hive gives
  itself a new machine.
* **Places and pose:** 1, seated (upright facing the glass, wrists in soft cuffs on the armrests).
* **Tended by:** Masks (sit behind it), Wrights (the reel drums).

## What it never does

She is talked with, never shown images of fear or grief; the filaments never touch her face, eyes or mouth; sessions at
most 2 game hours.

## The row

| | |
|---|---|
| block | 493 `hdev_mimic` "Mimic Glass", stool, light 4 |
| decks, halls | 1: `atelier` |
| tier | C |
| places | 1, pose `mimic` |
| release | "Open the cuffs" |
| power | 0.01 a place at work, let go first when a deck runs short |
| makes a game hour | mimic 0.06 |
| uses a game hour | lexicon 0 |
| holds | a tray of mimic 1 |
| wanted most by | the archive doctrine |

How the rates are read: her town's words are read, never used up.

The tile's state (`tile.st`), each key with the least change worth a push (0: any change):

| key | step | what it says |
|---|---|---|
| `rec` | 0.05 | the reel, 0..1 |
| `cov` | 0 | the glass covered |
| `dim` | 0.25 | dimmed, 0..1 |
| `spoil` | 0 | the reel spoiled |
| `mask` | 0 | a Mask sits behind it |
| `clue` | 0 | the filaments' places |

Its files: `sentient/hollow/kspec/mimic.py`, `sentient/hollow/dev_mimic.py`, `sentient/hollow/klines/mimic.py`,
`web/js/hollow/kind_mimic.js`, `web/js/hollow/pose_mimic.js`, `tests/kinds/mimic.py`. The design: plan.md WP-D6.2,
controls.md 4.1.9, client_arch.md 6.9, integration.md 2.1-2.3 (docs/factory-design/design/).
