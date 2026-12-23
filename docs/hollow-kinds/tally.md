# Tally Spindle (`tally`)

Status: planned, wave D3 (WP-D3.2). Its row (`sentient/hollow/kspec/tally.py`) is a stub with `live=False`: no hive
builds one, and its modules hold only the bones every kind starts from. The package that builds the kind replaces this
page with how it works.

The Hollow call it Nyrouss-Esk, "the count that does not sleep".

## What it is

A tall drum of glass vials on a bone spindle, each the twin of a band on someone's wrist and glowing with how she fares:
green well, amber hungry or cold, red hurt or drained, violet asleep, dim out of reach.

A fixture: a tall drum of hundreds of glass vials turning slowly on a bone spindle, each vial the twin of a band and
glowing with its wearer's live state - green well; amber hungry, thirsty, cold or foul; red drained, injured or
feverish; violet sedated or asleep; dim out of reach - while glyph swarms crawl over it like insects whenever the Cantor
re-sorts. It is the hive's live and fallible census between gradings: it knows only what the bands report. Keepers'
rounds are called from it (amber to a bowl or the Orchard, foul to the Lavage, low tone to the Drover's Ring, red to the
Arbour), the Carillon's calls follow it, the allocator reads it between gradings, and a vial going dim raises the
missing alarm with her last place.

## Where and how

* **Place:** deck 1 (the Fold): the Keepers' count-room, a high niche off the Intake Hub whose glow is seen across the
  hub.
* **Places and pose:** none (a fixture; holds nobody).
* **Tended by:** Keepers (read it, walk its rounds), the Cantor.

## What it never does

The band is a removable chitin bracelet over the sleeve: nothing on the body. A dropped band reads as its wearer where
it lies: a decoy that works once.

## The row

| | |
|---|---|
| block | 486 `hdev_tally` "Tally Spindle", cube, light 7 |
| decks, halls | 1: `tally_room` |
| tier | A |
| places | none: a fixture |
| power | 0.005 idle, let go second when a deck runs short |
| makes a game hour | census 1 |
| uses a game hour | nothing |
| holds | a tray of census 12 |

How the rates are read: what the bands tell it.

The tile's state (`tile.st`), each key with the least change worth a push (0: any change):

| key | step | what it says |
|---|---|---|
| `c` | 0.05 | [green, amber, red, violet, dim]: each colour's share |
| `sort` | 0 | sorts (a counter) |
| `tg` | 0 | tangled |
| `dimv` | 0 | vials gone dim (a counter) |

Its files: `sentient/hollow/kspec/tally.py`, `sentient/hollow/dev_tally.py`, `sentient/hollow/klines/tally.py`,
`web/js/hollow/kind_tally.js`, `tests/kinds/tally.py`. The design: plan.md WP-D3.2,
controls.md 4.1.2, client_arch.md 6.2, integration.md 2.1-2.3 (docs/factory-design/design/).
