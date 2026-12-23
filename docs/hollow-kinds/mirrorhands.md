# Mirror Hands (`mirrorhands`)

Status: planned, wave D6 (WP-D6.5). Its row (`sentient/hollow/kspec/mirrorhands.py`) is a stub with `live=False`: no
hive builds one, and its modules hold only the bones every kind starts from. The package that builds the kind replaces
this page with how it works.

The Hollow call it Thaesk-Venn, "the kept hands".

## What it is

Two long sleeves of glass lined with fine filaments. A woman good at a trade works it here on nothing, and every motion
of her hands is kept and given to the looms.

The hive copies human skill. A woman good at a trade - weaving, carving, kneading, stitching, setting bones, playing
strings - performs it on nothing while long glass sleeves lined with fine filaments record every motion of her hands.
The pattern goes into the hive's library, and every Labor Loom moves its crowned workers' hands with it: the factory's
parts grow finer and faster with each craft it takes. The purest image of the human farm - a person's craft drawn out of
her hands and installed in the machine - and her quiet errors become flaws in the looms' work.

## Where and how

* **Place:** deck 3 (the Engine Deck): the Atelier of Hands, behind a wall of dark glass at the Loom Hall (she sees the
  looms; the loom workers see her).
* **It may also grow** in an empty alcove of the lower decks (`ring_alcove_*`, `root_alcove_*`) when the hive gives
  itself a new machine.
* **Places and pose:** 1, working at a station (seated on a bone bench, forearms forward into the glass recording
  sleeves).
* **Tended by:** Wrights (install patterns in the looms), the Cantor (picks the skilled).

## What it never does

The sleeves lie over her own sleeves; nothing pierces or grips; sessions at most 3 game hours (a hand-strain floor).

## The row

| | |
|---|---|
| block | 514 `hdev_mirrorhands` "Mirror Hands", stool, light 4 |
| decks, halls | 3: `atelier_hands` |
| tier | C |
| places | 1, pose `mirrorhands` |
| release | "Free her" |
| power | 0.01 a place at work, let go first when a deck runs short |
| makes a game hour | hands 0.25 |
| uses a game hour | nothing |
| holds | a tray of hands 1 |

The tile's state (`tile.st`), each key with the least change worth a push (0: any change):

| key | step | what it says |
|---|---|---|
| `sk` | 0 | the trade, 0..5 |
| `rec` | 0.05 | the spool, 0..1 |
| `scr` | 0 | scrambled |
| `rest` | 0 | resting |

Its files: `sentient/hollow/kspec/mirrorhands.py`, `sentient/hollow/dev_mirrorhands.py`,
`sentient/hollow/klines/mirrorhands.py`, `web/js/hollow/kind_mirrorhands.js`, `web/js/hollow/pose_mirrorhands.js`,
`tests/kinds/mirrorhands.py`. The design: plan.md WP-D6.5, controls.md 4.3.8, client_arch.md 6.30, integration.md
2.1-2.3 (docs/factory-design/design/).
