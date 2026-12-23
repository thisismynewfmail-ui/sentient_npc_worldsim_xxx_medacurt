# Lavage Colonnade (`lavage`)

Status: planned, wave D3 (WP-D3.5). Its row (`sentient/hollow/kspec/lavage.py`) is a stub with `live=False`: no hive
builds one, and its modules hold only the bones every kind starts from. The package that builds the kind replaces this
page with how it works.

The Hollow call it Sseithl-Rau, "the cleansing walk".

## What it is

A moving floor of black scales under eight ribbed arches: five breathe a warm, dry antiseptic vapour, three breathe warm
air. Four walk through at a time, just as they are, and come out clean.

Herd hygiene as a conveyor. A moving floor of overlapping black scales walks a line of four through eight ribcage
arches: five breathe a faint, warm, dry antiseptic vapour from lamprey-mouth nozzles - lumen-warmed, absorbed and gone
before it settles - and three breathe warm air and glow dull orange; the ribs flex in a peristaltic wave from entry to
exit and the wrist loops glide on an overhead rail. Foul stock is what infects at the needle lines and clouds the gems,
so newcomers and every foul ward pass through before the blood line. The hiss hides whispers - a place to pass news -
and stopping dead stops the floor: a small, real resistance the Sentinels learn to watch.

## Where and how

* **Place:** deck 1 (the Fold): the Intake Lane between the Fold station and the Intake Hub (a short second colonnade at
  the Shelf Wards' head in large hives).
* **Places and pose:** 4, walking (on the moving floor, a loose loop at the right wrist on a cord sliding along the
  overhead rail; positions move with the floor's phase).
* **Tended by:** Keepers (lines of four in, out to the Carousel), Wrights (arches, floor, the vapour's antiseptic).

## What it never does

Entirely dry and always clothed: a faint, warm, dry antiseptic vapour (34-38 C) and warm air (at most 45 C), absorbed
and gone - no water at any point; her clothes stay dry and are drawn exactly as they are; no scrubbing and no touch; the
floor stops if anyone falls, stands still 3 s or drops under consciousness 0.6, and the loop slackens (nobody dragged).

## The row

| | |
|---|---|
| block | 568 `hdev_lavage` "Lavage Colonnade", carpet, light 4 |
| decks, halls | 1: `lavage_lane`, `shelf_s` |
| tier | B |
| places | 4, pose `lavage`; not counted as room for captives |
| release | "Slip her loop" |
| power | 0.004 a place at work, let go second when a deck runs short |
| makes a game hour | nothing |
| uses a game hour | torque 0.3; heat 0.01 |

How the rates are read: the floor; its vapour and its air are dry, and it draws no water.

The tile's state (`tile.st`), each key with the least change worth a push (0: any change):

| key | step | what it says |
|---|---|---|
| `d` | 0.1 | metres the floor has moved, 0..24 |
| `v` | 0.02 | the floor's speed, 0..0.6 m/s |
| `vap` | 0.25 | the vapour, 0..1 |
| `ht` | 0.25 | the warm arches, 0..1 |
| `jam` | 0 | the floor jammed |
| `n` | 0 | walkers, 0..4 |

Its files: `sentient/hollow/kspec/lavage.py`, `sentient/hollow/dev_lavage.py`, `sentient/hollow/klines/lavage.py`,
`web/js/hollow/kind_lavage.js`, `web/js/hollow/pose_lavage.js`, `tests/kinds/lavage.py`. The design: plan.md WP-D3.5,
controls.md 4.1.6, client_arch.md 6.6, integration.md 2.1-2.3 (docs/factory-design/design/).
