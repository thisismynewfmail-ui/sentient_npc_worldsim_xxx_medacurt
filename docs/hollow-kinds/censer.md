# Lull Censer (`censer`)

Status: planned, wave D5 (WP-D5.1). Its row (`sentient/hollow/kspec/censer.py`) is a stub with `live=False`: no hive
builds one, and its modules hold only the bones every kind starts from. The package that builds the kind replaces this
page with how it works.

The Hollow call it Vohra-Iru, "the slow breath".

## What it is

A thurible-organ of chitin and smoked glass on a chain of vertebrae. Its bone tines quiver with the ward's unrest, and
when they quiver hard enough it breathes a pale haze that dulls fear.

A tall thurible-organ of black chitin and smoked glass swinging slowly on a chain of vertebrae; a crown of bone tines
quivers with the ward's noise - their tremor is the disquiet. When disquiet rises its ribs contract and a pale
violet-amber haze billows from gill-slits and sinks over the tiers: fear dulled, bodies slowed, songs stopping mid-line.
Cheap quiet at a price: sedated blood sets cloudy gems and poorer cells and a hazed mind reads slowly, so the Cantor
must choose between a quiet ward and clear stock - or quiet it by voice (the Murmur, the Consoler) instead. Its charges
are the Hush Cradles' own condensate: the hive wastes nothing.

## Where and how

* **Place:** deck 1 (the Fold): hanging 6-8 blocks up over each Shelf Ward gallery and over the deep pens (a chain-pull
  console on the floor).
* **Places and pose:** none (a fixture; acts on a ward).
* **Tended by:** Wrights (refill), Keepers (call a breath when a ward riots), the Cantor (reads disquiet).

## What it never does

Never above sedation 0.4 from all sources together; no breath while anyone in reach is under consciousness 0.5 or SpO2
94 or already over sedation 0.35; at most 6 breaths a game day; the Hollow immune; it clears in minutes; the resin is
never usable on a person as an item.

## The row

| | |
|---|---|
| block | 566 `hdev_censer` "Lull Censer", cube, light 4 |
| decks, halls | 1: `shelf_s`, `shelf_n`, `pens_d1` |
| tier | A |
| places | none: a fixture |
| power | 0.005 idle, let go second when a deck runs short |
| makes a game hour | calm 0.3 |
| uses a game hour | resin 0.25 |
| holds | adds room for resin 6; a tray of resin 4 |

How the rates are read: while it breathes; a charge of resin is four breaths.

The tile's state (`tile.st`), each key with the least change worth a push (0: any change):

| key | step | what it says |
|---|---|---|
| `dq` | 0.1 | the ward's disquiet, 0..1 |
| `hz` | 0.25 | the haze, 0..1 |
| `ch` | 0.1 | the charge of resin, 0..1 |
| `cap` | 0 | capped |
| `crack` | 0 | cracked |
| `br` | 0 | breaths (a counter) |

Its files: `sentient/hollow/kspec/censer.py`, `sentient/hollow/dev_censer.py`, `sentient/hollow/klines/censer.py`,
`web/js/hollow/kind_censer.js`, `tests/kinds/censer.py`. The design: plan.md WP-D5.1,
controls.md 4.1.4, client_arch.md 6.4, integration.md 2.1-2.3 (docs/factory-design/design/).
