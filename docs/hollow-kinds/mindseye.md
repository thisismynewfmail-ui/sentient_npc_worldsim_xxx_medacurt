# Mind's-Eye Lathe (`mindseye`)

Status: planned, wave D6 (WP-D6.4). Its row (`sentient/hollow/kspec/mindseye.py`) is a stub with `live=False`: no hive
builds one, and its modules hold only the bones every kind starts from. The package that builds the kind replaces this
page with how it works.

The Hollow call it Vesisk-Ithe, "the slate that imagines for us".

## What it is

A tall slab of clouded resin where fragments of a machine glow. The Hollow cannot imagine; whiskers resting at her
temples draw what her mind completes, line by line, into plans they will build.

The Hollow cannot imagine - they grow only what they have grown before. A woman reclines facing a tall slab of pale,
clouded resin where fragments of an alien machine glow - the device the Cantor names as its bottleneck; what her mind
completes, fine filament whiskers resting at her temples draw out as glowing lines that creep across the slab. Upgrades,
the Wrights' speed and the growth plans (which kind grows into which reserved alcove) are designed by captives - and a
designer's quiet flaw, built into the plan on purpose, is slow-burning sabotage that surfaces days later as a fault.
Stolen tools from the vaults sit on its reference shelf; each wears out a design.

## Where and how

* **Place:** deck 3 (the Engine Deck): the Wrights' Studio off the Loom Hall, beside the crown racks.
* **It may also grow** in an empty alcove of the lower decks (`ring_alcove_*`, `root_alcove_*`) when the hive gives
  itself a new machine.
* **Places and pose:** 1, reclined (30 degrees in a tall chair facing the slab, wrists in soft cuffs on the armrests).
* **Tended by:** Wrights (apply designs, grow devices), the Cantor (names the bottleneck).

## What it never does

The whiskers rest on the skin at the temples, never piercing; sessions at most 3 game hours; headache bounded.

## The row

| | |
|---|---|
| block | 513 `hdev_mindseye` "Mind's-Eye Lathe", chair, light 5 |
| decks, halls | 3: `wright_studio` |
| tier | C |
| places | 1, pose `mindseye` |
| release | "Open the cuffs" |
| power | 0.02 a place at work, let go first when a deck runs short |
| makes a game hour | designs 0.15 |
| uses a game hour | tools 1 |
| holds | adds room for designs 3; a tray of designs 1 |
| wanted most by | the archive doctrine |

How the rates are read: a tool a design.

The tile's state (`tile.st`), each key with the least change worth a push (0: any change):

| key | step | what it says |
|---|---|---|
| `des` | 0.05 | the design, 0..1 |
| `rest` | 0 | resting |
| `smear` | 0 | smeared |
| `tools` | 0 | the fragments on the slab (item keys) |
| `kind` | 0 | the kind it works on |

Its files: `sentient/hollow/kspec/mindseye.py`, `sentient/hollow/dev_mindseye.py`, `sentient/hollow/klines/mindseye.py`,
`web/js/hollow/kind_mindseye.js`, `web/js/hollow/pose_mindseye.js`, `tests/kinds/mindseye.py`. The design: plan.md
WP-D6.4, controls.md 4.3.7, client_arch.md 6.29, integration.md 2.1-2.3 (docs/factory-design/design/).
