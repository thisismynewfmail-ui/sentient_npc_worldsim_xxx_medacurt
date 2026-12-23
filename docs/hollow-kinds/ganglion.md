# Ganglion (`ganglion`)

Status: planned, wave D5 (WP-D5.4). Its row (`sentient/hollow/kspec/ganglion.py`) is a stub with `live=False`: no hive
builds one, and its modules hold only the bones every kind starts from. The package that builds the kind replaces this
page with how it works.

The Hollow call it Sseitesh-Esk, "where the will passes".

## What it is

A narrow seat of bone grown into a knot of the hive's nerve-trunk. Every order passes through the mind of the woman in
it, her palms on two glowing plates: she hears the hive think, and the crowns hold by her.

The Cantor's will reaches its devices and its Thrall Crowns along a nerve-trunk - a translucent cable-bundle two blocks
wide, glowing filaments inside, climbing the column from the dais and branching along every hall's ceiling; every order
is a spark running from the dais to its device, so the factory's traffic of commands is visible everywhere. At each
junction the signal must pass through a living human mind to be amplified and cleaned, because the hive's own tissue is
too slow. A woman sits in a narrow bone seat grown into the knot, palms flat on two glowing plates, glass contact
filaments resting on her scalp; her mind leaks into the signal - she glimpses other halls and hears orders as they pass
- and the swollen knot flickers with her feeling (white for fear, red-violet for anger, steady green for calm). Her
alertness is the deck's nerve, and the crowns grip by it. The relays' coordinated scream - two or three knots at once -
slackens every crown on their decks: the most powerful rebellion in the factory, and it needs women who have never met
to agree (tapping patterns along the trunk is how they learn to).

## Where and how

* **Place:** every deck: a relay niche on each deck's landing of the Vital Column (the trunk's root at the Cantor's dais
  on deck 2), and branch knots in the big halls (the Sanguine Hall, the Galley Hall, the Shelf Wards) in large hives
  (3/5 in medium/large hives).
* **It may also grow** in an empty alcove of the lower decks (`ring_alcove_*`, `root_alcove_*`) when the hive gives
  itself a new machine.
* **Places and pose:** 1, seated (in a narrow bone seat, back to a ribbed spine-plate, palms flat on two glowing plates
  in soft webbing).
* **Tended by:** the Cantor (its will runs through it), Wrights (knots, re-grounding), Keepers (shifts).

## What it never does

Contact filaments resting on the scalp only - no needles; she is never kept awake (dozing only makes the deck's nerve
noisy) and she can still faint; shifts at most 8 game hours, rotation at nerve strain 0.6; the glimpses stop within a
game hour of release; the plates go dark before any grounding, which runs through the knot's own rod, never through her.

## The row

| | |
|---|---|
| block | 595 `hdev_ganglion` "Ganglion", stool, light 5 |
| decks, halls | 1, 2, 3: `landing_d1`, `shelf_s`, `landing_d2`, `sanguine`, `landing_d3`, `galley_hall`, `coil_hall` |
| tier | B |
| places | 1, pose `ganglion` |
| release | "Free her palms" |
| power | 0.01 a place at work, let go third when a deck runs short |
| makes a game hour | nerve 1 |
| uses a game hour | nothing |
| wanted most by | the choir doctrine |

The tile's state (`tile.st`), each key with the least change worth a push (0: any change):

| key | step | what it says |
|---|---|---|
| `nv` | 0.05 | nerve, 0..1 |
| `fe` | 0 | what the deck feels: 0 calm, 1 fear, 2 anger, 3 hope |
| `fid` | 0.1 | fidelity, 0..1 |
| `sh` | 0 | shunted |
| `gnd` | 0 | grounded |
| `damp` | 0 | damped |

Its files: `sentient/hollow/kspec/ganglion.py`, `sentient/hollow/dev_ganglion.py`, `sentient/hollow/klines/ganglion.py`,
`web/js/hollow/kind_ganglion.js`, `web/js/hollow/pose_ganglion.js`, `tests/kinds/ganglion.py`. The design: plan.md
WP-D5.4, controls.md 4.3.11, client_arch.md 6.33, integration.md 2.1-2.3 (docs/factory-design/design/).
