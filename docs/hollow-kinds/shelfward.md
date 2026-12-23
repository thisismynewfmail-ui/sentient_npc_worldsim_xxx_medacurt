# Shelf Ward (`shelfward`)

Status: planned, wave D3 (WP-D3.3). Its row (`sentient/hollow/kspec/shelfward.py`) is a stub with `live=False`: no hive
builds one, and its modules hold only the bones every kind starts from. The package that builds the kind replaces this
page with how it works.

The Hollow call it Azoul-Oss, "the shelving of the stock".

## What it is

One tier of the ward: ten niches cut into ribbed bone, each long enough to lie down in, shut by a black grille that
slides up on sap. Every step taken on the sprung floors winds the springs that hold the grilles shut.

The herd's home between stations - cheaper than a berth (no stasis power) and quieter than a pen. Each device is one
tier of a gallery wall: ten niches cut into ribbed bone, 2 high, 1 wide, 2 deep, each shut by a black ribbed grille that
slides up on sap; tendon feed-tubes ripple along the tier and drip gel and water into a basin in every niche. Hundreds
of faces at grilles, tier above tier - the factory's overwhelming image of scale - and its richest social space: whisper
chains along a tier, knocking codes, songs at night, a hand through the bars toward the next niche. Every niche floor is
a sprung treadle: each step she takes winds the ward's grille springs, so the herd's own restlessness holds the grilles
shut through a power failure - and stillness, chosen together, lets the springs run down.

## Where and how

* **Place:** deck 1 (the Fold): the Shelf Wards (the Catacomb): two long vaulted galleries 8-10 high joined at their
  heads by the Bell-Well; two tiers a wall (three in large hives) on fixed bone catwalks and stairs.
* **Places and pose:** 10, free in her niche - sitting, lying flat, curled, or standing at the grille (the pen's loose
  mind: knock, whisper, sing, comfort through the bars).
* **Tended by:** Keepers (orders in and out; bowls when the spouts run dry), Sentinels (the gallery heads), Drones (the
  spout lines), the Cantor (reads disquiet and miasma).

## What it never does

No restraint at all; every niche long enough to lie flat; held at 18 C or more; the springs are wound only by her own
free movement; fixed, railed catwalks and stairs, never a moving gantry; no ward illness - miasma only lowers
hygiene-linked yields.

## The row

| | |
|---|---|
| block | 487 `hdev_shelfward` "Shelf Ward Tier", carpet, light 3 |
| decks, halls | 1: `shelf_s`, `shelf_n` |
| tier | A |
| places | 10, pose `shelfward` |
| release | "Raise the grille" |
| power | 0.001 a place at work, let go fourth when a deck runs short |
| makes a game hour | mainspring 0.004 |
| uses a game hour | sap 0.002; heat 0.002 |
| wanted most by | the transport doctrine |

How the rates are read: the springs' wind a woman moving; sap a grille lift. Her gel and water are the wards' care draw,
not the tier's.

The tile's state (`tile.st`), each key with the least change worth a push (0: any change):

| key | step | what it says |
|---|---|---|
| `g` | 0 | grilles open (10 bits) |
| `w` | 0.1 | the springs' wind, 0..1 |
| `sp` | 0 | the spouts open |
| `lamp` | 0.25 | the floor lamps, 0..1 |
| `dq` | 0.1 | disquiet, 0..1 |
| `bled` | 0 | the springs bled |
| `jam` | 0 | grilles jammed open (10 bits) |
| `clue` | 0 | the niche glyphs' places |

Its files: `sentient/hollow/kspec/shelfward.py`, `sentient/hollow/dev_shelfward.py`,
`sentient/hollow/klines/shelfward.py`, `web/js/hollow/kind_shelfward.js`, `web/js/hollow/pose_shelfward.js`,
`tests/kinds/shelfward.py`. The design: plan.md WP-D3.3, controls.md 4.1.3, client_arch.md 6.3, integration.md 2.1-2.3
(docs/factory-design/design/).
