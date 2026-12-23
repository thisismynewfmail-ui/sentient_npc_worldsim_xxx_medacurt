# Ichor Bellows (`bellows`)

Status: planned, wave D4 (WP-D4.4). Its row (`sentient/hollow/kspec/bellows.py`) is a stub with `live=False`: no hive
builds one, and its modules hold only the bones every kind starts from. The package that builds the kind replaces this
page with how it works.

The Hollow call it Uloura-Seth, "the breathing sleeves".

## What it is

An open ribbed bed. Dark sleeves over bone hoops press her arms and lower legs in slow waves, over her clothes; a fine
line draws plasma, the hive's ichor is filtered from it, and the rest goes back.

The Hollow mend in a bath of ichor - the clear fraction of human plasma, carrying a trace of lumen. Rows of women lie on
open ribbed beds while segmented sleeves of dark membrane over bone hoops - like huge ribbed caterpillars - breathe in
slow travelling waves from wrist to shoulder and from ankle to knee, over the clothes; a single fine line in the inner
elbow draws plasma that a membrane filters into ichor, the rest returned, and glinting droplets race up hair-fine
capillaries into a crown of faintly green flasks at the bed's head. Rows of beds pulsing out of step: a hall that
breathes. The aliens' own healing, the Spinneret's gland, the Bloom's flasks and the Arbour's resin drink it; a wounded
alien mends more slowly while ichor is short, and the hive's ichor target never rises with its wounds - fighting the
Hollow never draws more from the women.

## Where and how

* **Place:** deck 2 (the Sanguine Works): the Lower Ward off the Sanguine Hall, beside the aliens' Mending Hall (rest
  niches): rows of six to ten beds head to head.
* **It may also grow** in an empty alcove of the lower decks (`ring_alcove_*`, `root_alcove_*`) when the hive gives
  itself a new machine.
* **Places and pose:** 1, lying (supine, a bolster under the knees, arms and lower legs in the sleeves over her
  clothes).
* **Tended by:** Drones (flasks to the niches), Keepers, Wrights; wounded units at the niches.

## What it never does

No lymph cannula and no needle fields: one fine needle line in the inner elbow draws plasma that is filtered and
returned; the sleeves press only over the clothes and are capped; thirst 0.7, a plasma floor or blood pressure under 95
stops it.

## The row

| | |
|---|---|
| block | 500 `hdev_bellows` "Ichor Bellows", carpet, light 4 |
| decks, halls | 2: `lower_ward`, `sanguine` |
| tier | A |
| places | 1, pose `bellows` |
| release | "Open the four limb latches" |
| power | 0.005 a place at work, let go third when a deck runs short |
| makes a game hour | ichor 35, lumen 0.23 |
| uses a game hour | water 0.04; heat 0.005 |
| holds | adds room for ichor 300; a tray of ichor 6 |
| wanted most by | the harvest doctrine |

How the rates are read: ml of ichor; the water is what the draw takes, given back at her lips.

The tile's state (`tile.st`), each key with the least change worth a push (0: any change):

| key | step | what it says |
|---|---|---|
| `wv` | 0.1 | the wave's pace, 0..1 |
| `pr` | 0.1 | its pressure, 0..1 |
| `fl` | 0.05 | the flask, 0..1 |
| `punct` | 0 | the tank punctured |
| `back` | 0 | flushed back |

Its files: `sentient/hollow/kspec/bellows.py`, `sentient/hollow/dev_bellows.py`, `sentient/hollow/klines/bellows.py`,
`web/js/hollow/kind_bellows.js`, `web/js/hollow/pose_bellows.js`, `tests/kinds/bellows.py`. The design: plan.md WP-D4.4,
controls.md 4.2.4, client_arch.md 6.16, integration.md 2.1-2.3 (docs/factory-design/design/).
