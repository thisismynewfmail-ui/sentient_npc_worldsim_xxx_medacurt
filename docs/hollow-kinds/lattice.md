# Reckoning Lattice (`lattice`)

Status: planned, wave D6 (WP-D6.1). Its row (`sentient/hollow/kspec/lattice.py`) is a stub with `live=False`: no hive
builds one, and its modules hold only the bones every kind starts from. The package that builds the kind replaces this
page with how it works.

The Hollow call it Kaeyrek-Tesh, "the ring that counts".

## What it is

Six tall thrones of bone in a ring, filaments fine as frost resting on the hair. Between them a sphere of glyphs turns
through the hive's sums: which road is empty at dusk, how thin a town's watch is.

The Cantor's will is slow and narrow; human minds are fast guessers. Six women sit on tall bone thrones in a ring, the
thrones' backs curving inward overhead like the fingers of a closing hand, fine filaments resting on their hair; between
the fingertips a sphere of light-glyphs turns through the hive's sums - when a town's watch is thinnest, which road is
empty at dusk, how far the ship can fly on what it holds. Their consensus sharpens every mission; their quiet collusion
(agreeing on wrong answers) saves people outside, at the risk of the hive's cross-check. It is the first reader of the
places the Memory Loom drew out of captives.

## Where and how

* **Place:** deck 2 (the Sanguine Works): the Choir Crown: the Cognition Vault off the Cantor's dais (the Nexus), a
  round room 9 across and 6 high.
* **Places and pose:** 6, seated (upright on thrones facing inward, wrists in soft cuffs, a frost-fine filament net
  resting on the hair).
* **Tended by:** the Cantor (reads the sums), Wrights, Keepers.

## What it never does

Not a Thrall Crown - no commands and no pulses; the filaments rest on the hair; sessions at most 4 game hours; a mind
drops out at energy 0.15 or head pain 0.4; headache bounded.

## The row

| | |
|---|---|
| block | 505 `hdev_lattice` "Reckoning Lattice", chair, light 6 |
| decks, halls | 2: `cognition_vault` |
| tier | C |
| places | 6, pose `lattice` |
| release | "Open the cuffs" |
| power | 0.005 a place at work + 0.005 idle, let go first when a deck runs short |
| makes a game hour | reckon 0.05 |
| uses a game hour | known 0, known_places 0 |
| wanted most by | the archive doctrine |

How the rates are read: a mind in the ring; the towns and roads the hive knows are read, never used up.

The tile's state (`tile.st`), each key with the least change worth a push (0: any change):

| key | step | what it says |
|---|---|---|
| `sum` | 0.05 | the sum, 0..1 |
| `cons` | 0.05 | the consensus, 0..1 |
| `cnt` | 0 | sums agreed (a counter) |
| `mind` | 0 | minds in the ring (6 bits) |
| `pause` | 0 | paused |
| `fal` | 0 | a false sum |
| `clue` | 0 | the rings' offsets |

Its files: `sentient/hollow/kspec/lattice.py`, `sentient/hollow/dev_lattice.py`, `sentient/hollow/klines/lattice.py`,
`web/js/hollow/kind_lattice.js`, `web/js/hollow/pose_lattice.js`, `tests/kinds/lattice.py`. The design: plan.md WP-D6.1,
controls.md 4.2.9, client_arch.md 6.21, integration.md 2.1-2.3 (docs/factory-design/design/).
