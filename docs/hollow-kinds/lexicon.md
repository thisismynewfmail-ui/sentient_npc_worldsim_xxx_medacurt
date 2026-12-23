# Lexicon Well (`lexicon`)

Status: planned, wave D6 (WP-D6.3). Its row (`sentient/hollow/kspec/lexicon.py`) is a stub with `live=False`: no hive
builds one, and its modules hold only the bones every kind starts from. The package that builds the kind replaces this
page with how it works.

The Hollow call it Ithaex-Venn, "the well of words".

## What it is

A lectern-chair under a horn of bone. Stolen things are set before her one at a time and the horn keeps what she calls
them: streets, mills, tools, the greeting at the baker's - so that a Mask can talk like her neighbours.

Where the vault's dead goods become economy. Tendrils set one stolen thing at a time on a chitin tray before a seated
woman and a bone horn records what she calls it - streets, mills, tools, dishes, the greeting at the baker's - so a Mask
working her town talks like its men. Then the Well routes the item on: food by goods capsule to the Gut (the Palate),
tools to the Wrights' Studio (the Mind's-Eye Lathe), stolen medicine to the Mending Arbour, coins to the Masks' cover
purse, valuables as a Mask's lure-trade bait. Her lies (a wrong name for a street) become a Mask's slips in town:
resistance in the hive saving people outside.

## Where and how

* **Place:** deck 1 (the Fold): the Atelier of Faces, directly under the Vault Hall (stolen goods come down a chute).
* **Places and pose:** 1, seated (a lectern-chair, wrists in soft cuffs on the armrests).
* **Tended by:** Drones (carry from the vaults), Masks (listen at the horn), Wrights.

## What it never does

No procedure on the body; sessions at most 3 game hours (a hoarseness floor).

## The row

| | |
|---|---|
| block | 572 `hdev_lexicon` "Lexicon Well", chair, light 4 |
| decks, halls | 1: `atelier` |
| tier | C |
| places | 1, pose `lexicon` |
| release | "Open the cuffs" |
| power | 0.01 a place at work, let go first when a deck runs short |
| makes a game hour | lexicon 0.08, food 0, tools 0, medicine 0, money 0 |
| uses a game hour | hoard 10 |
| wanted most by | the archive doctrine |

How the rates are read: things sorted a game hour: food, tools, medicine and coin go where the tray sends them, by their
number.

The tile's state (`tile.st`), each key with the least change worth a push (0: any change):

| key | step | what it says |
|---|---|---|
| `it` | 0 | the thing on the tray (an item key) |
| `rt` | 0 | where it goes, -1 or 0..4 |
| `q` | 0 | things waiting |
| `salt` | 0 | wrong words salted in |

Its files: `sentient/hollow/kspec/lexicon.py`, `sentient/hollow/dev_lexicon.py`, `sentient/hollow/klines/lexicon.py`,
`web/js/hollow/kind_lexicon.js`, `web/js/hollow/pose_lexicon.js`, `tests/kinds/lexicon.py`. The design: plan.md WP-D6.3,
controls.md 4.1.10, client_arch.md 6.10, integration.md 2.1-2.3 (docs/factory-design/design/).
