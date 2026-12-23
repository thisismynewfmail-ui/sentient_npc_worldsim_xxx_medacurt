# Palate (`palate`)

Status: planned, wave D2 (WP-D2.3). Its row (`sentient/hollow/kspec/palate.py`) is a stub with `live=False`: no hive
builds one, and its modules hold only the bones every kind starts from. The package that builds the kind replaces this
page with how it works.

The Hollow call it Ulehhssa-Oss, "the tasting fold".

## What it is

A seat grown into the wall of the hive's gut. A small bone cup is offered, a spoonful she may refuse, and her face
teaches the hive what people can stomach - in time, what her own home tastes like.

At the bottom of the factory the hive digests what it gathers - food taken from pockets, grain from raided carts, the
vaults' spoilage - into the grey-green gel of its vines, peristaltic bulges rolling a glowing slurry along the loops. It
does not know what people can stomach, so it asks: a woman seated in a fold of the gut tastes each batch from a bone cup
on a jointed arm (a spoonful she may refuse) and her face teaches the recipe. Then it learns to make the gel taste of
her home - her mother's bread - so the herd stops refusing: comfort used as conditioning. The gut's crust is salt.

## Where and how

* **Place:** deck 3 (the Engine Deck): the Gut Hall at the Vital Column's foot: a great coiled gut of translucent
  flesh-resin loops along the deck under the food chute, with tasting folds at intervals.
* **It may also grow** in an empty alcove of the lower decks (`ring_alcove_*`, `root_alcove_*`) when the hive gives
  itself a new machine.
* **Places and pose:** 1, reclined (in a chair grown into the gut wall, head back on a rest, forearms in shallow troughs
  with loose cuffs).
* **Tended by:** Drones (feed the gut from the vaults and gullets), Wrights, Keepers.

## What it never does

She may refuse every batch and can always turn her head away; the cup withdraws above nausea 0.4 - never retching; no
carrion; the home flavour's hush fades after release.

## The row

| | |
|---|---|
| block | 511 `hdev_palate` "Palate", chair, light 4 |
| decks, halls | 3: `landing_d3` |
| tier | A |
| places | 1, pose `palate` |
| release | "Open the cuffs" |
| power | 0.005 a place at work, let go second when a deck runs short |
| makes a game hour | gel 0.16, salt 0.03, gel_q 0.02, home 0.05 |
| uses a game hour | food 4, water 0.05 |
| holds | adds room for salt 6, gel 10; a tray of gel 4, salt 10 |

How the rates are read: four items digested a game hour; the taster's face teaches gel_q and home.

The tile's state (`tile.st`), each key with the least change worth a push (0: any change):

| key | step | what it says |
|---|---|---|
| `bt` | 0.1 | the batch, 0..1 |
| `home` | 0 | a batch of her own home |
| `cup` | 0 | the cup is offered |
| `gel` | 0.1 | the gel, 0..1 |
| `sour` | 0 | the batch soured |
| `clue` | 0 | the ferment's order |

Its files: `sentient/hollow/kspec/palate.py`, `sentient/hollow/dev_palate.py`, `sentient/hollow/klines/palate.py`,
`web/js/hollow/kind_palate.js`, `web/js/hollow/pose_palate.js`, `tests/kinds/palate.py`. The design: plan.md WP-D2.3,
controls.md 4.3.5, client_arch.md 6.27, integration.md 2.1-2.3 (docs/factory-design/design/).
