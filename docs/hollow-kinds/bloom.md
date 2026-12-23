# Root Bloom (`bloom`)

Status: planned, wave D4 (WP-D4.5). Its row (`sentient/hollow/kspec/bloom.py`) is a stub with `live=False`: no hive
builds one, and its modules hold only the bones every kind starts from. The package that builds the kind replaces this
page with how it works.

The Hollow call it Oruiranx-Arath, "the root of the hive".

## What it is

A trough-bed of bone ribs under five hanging flasks of living glass. The young cells in her blood grow white coral
there, and from three ripe flasks the hive grows itself a new machine.

The hive is grown, not built - its devices, walls and organs - and growth needs living stem cells the Hollow cannot
make. A tonic pricked into her upper arm through the sleeve moves stem cells into her blood over two game days (a dull
ache, eased); then she lies four hours in a trough-bed of bone ribs like an opened ribcage while a slow apheresis
gathers them into five hanging flasks of living glass, veined red and green, where white coral tissue branches. Three
ripe flasks and a Wright grows a new device into a reserved alcove over a game day - what grows is the Cantor's choice
from the Lathe's plans and its shortages; one flask regrows a broken device. The factory grows out of its captives'
blood, and she can see what will grow next.

## Where and how

* **Place:** deck 2 (the Sanguine Works): the Root Hall at the far end of the Warm Gallery, where the hive grows (growth
  alcoves branch from here and from every deck).
* **It may also grow** in an empty alcove of the lower decks (`ring_alcove_*`, `root_alcove_*`) when the hive gives
  itself a new machine.
* **Places and pose:** 1, lying (supine in the trough-bed, a line in each inner elbow).
* **Tended by:** Wrights (cut down flasks, grow devices), the Cantor (chooses what grows), Keepers.

## What it never does

Blood collection only - no puncture of the bone; the tonic is a needle prick through the sleeve; the bone ache bounded
and eased; an ache under the left ribs stops it and bars her; never two cycles within 20 game days, at most three.

## The row

| | |
|---|---|
| block | 579 `hdev_bloom` "Root Bloom", carpet, light 5 |
| decks, halls | 2: `root_hall`, `warm_gallery` |
| tier | A |
| places | 1, pose `bloom` |
| release | "Release her" |
| power | 0.02 a place at work, let go third when a deck runs short |
| makes a game hour | bloom 1 |
| uses a game hour | ichor 60; heat 0.02 |
| holds | adds room for bloom 3; a tray of bloom 3 |
| wanted most by | the harvest doctrine |

How the rates are read: a cycle.

The tile's state (`tile.st`), each key with the least change worth a push (0: any change):

| key | step | what it says |
|---|---|---|
| `mob` | 0.05 | the young cells in her blood, 0..1 |
| `col` | 0.05 | the column, 0..1 |
| `fl` | 0.1 | [5] the flasks, 0..1 |
| `sep` | 0.1 | the separator, 0..1 |
| `chill` | 0 | chilled |
| `wth` | 0 | the withered flask, -1 or 0..4 |

Its files: `sentient/hollow/kspec/bloom.py`, `sentient/hollow/dev_bloom.py`, `sentient/hollow/klines/bloom.py`,
`web/js/hollow/kind_bloom.js`, `web/js/hollow/pose_bloom.js`, `tests/kinds/bloom.py`. The design: plan.md WP-D4.5,
controls.md 4.2.5, client_arch.md 6.17, integration.md 2.1-2.3 (docs/factory-design/design/).
