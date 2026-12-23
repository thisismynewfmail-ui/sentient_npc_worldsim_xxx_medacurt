# Galvanic String (`galvanic`)

Status: planned, wave D1 (WP-D1.3). Its row (`sentient/hollow/kspec/galvanic.py`) is a stub with `live=False`: no hive
builds one, and its modules hold only the bones every kind starts from. The package that builds the kind replaces this
page with how it works.

The Hollow call it Khaessa-Iru, "the strung".

## What it is

Eight stools in eight ribbed shells, wired one to the next. Forearms on warm sealed cushions, palms on resin plates:
each woman is a cell, too faint a current to feel, and one empty shell drops the whole string.

Baseload power beside the walking wheel. Each seated woman is a cell: her sleeved forearms rest on warm membrane
cushions of sealed brine-gel and her palms on resin plates that draw the faint potential of her nerves through
lumen-doped coils, and eight cells are wired in series - the voltage adds, the weakest cell sets the current, one open
cell drops the string. Braided black nerve-cables carry a running light cell to cell to a man-high voltaic pile of bone
and glass discs crawling with green arcs; when a cell opens the light stops dead and drains away. Eight lives bound
together: the weakest woman carries the blame and the care of all eight, the string's women learn to share out the
effort - solidarity the panel shows - and it is a natural quiet-rescue puzzle (bridge, then free).

## Where and how

* **Place:** deck 3 (the Engine Deck): the Coil Hall beside the Lumen Dynamos and the power trunk; a string of eight
  along each wall.
* **Places and pose:** 8, seated (upright on a bone stool inside a ribbed half-shell, sleeved forearms resting on the
  sealed gel cushions, palms on ribbed plates under soft straps).
* **Tended by:** Wrights (bridge, restart, the pile), Keepers (rotation), the Cantor (staffs it on power shortfalls).

## What it never does

The current through her is imperceptible; the draw tapers above drain 0.5 and at 0.7 her cell shunts itself (the string
runs at seven-eighths rather than pressing on the others); the brine-gel is sealed in warm membrane cushions (capped)
under her sleeved forearms: her sleeves stay dry.

## The row

| | |
|---|---|
| block | 585 `hdev_galvanic` "Galvanic String", stool, light 5 |
| decks, halls | 3: `coil_hall` |
| tier | A |
| places | 8, pose `galvanic` |
| release | "Unstrap her" |
| power | makes it |
| makes a game hour | power 0.075, heat 0.05, lumen 0 |
| uses a game hour | salt 0.02, water 0.1, charge 0.2 |
| holds | adds room for lumen 20 |
| wanted most by | the labor doctrine |

How the rates are read: a closed cell; lumen from what the decks leave over; salt and water a running string, the charge
a restart.

The tile's state (`tile.st`), each key with the least change worth a push (0: any change):

| key | step | what it says |
|---|---|---|
| `cur` | 0.05 | the current, 0..1 |
| `cells` | 0 | shells closed (8 bits) |
| `br` | 0 | shells bridged (8 bits) |
| `open` | 0 | the string open |
| `pile` | 0.1 | the pile's charge, 0..1 |
| `q` | 0.1 | [8] each cell's charge, 0..1 |

Its files: `sentient/hollow/kspec/galvanic.py`, `sentient/hollow/dev_galvanic.py`, `sentient/hollow/klines/galvanic.py`,
`web/js/hollow/kind_galvanic.js`, `web/js/hollow/pose_galvanic.js`, `tests/kinds/galvanic.py`. The design: plan.md
WP-D1.3, controls.md 4.3.1, client_arch.md 6.23, integration.md 2.1-2.3 (docs/factory-design/design/).
