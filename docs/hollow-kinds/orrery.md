# Haem Orrery (`orrery`)

Status: planned, wave D4 (WP-D4.1). Its row (`sentient/hollow/kspec/orrery.py`) is a stub with `live=False`: no hive
builds one, and its modules hold only the bones every kind starts from. The package that builds the kind replaces this
page with how it works.

The Hollow call it Morauveth-Ulm, "the turning red".

## What it is

Three rings of dark glass turn over a reclined woman; her blood separates in them, the cells are kept, the rest goes
back.

The factory's flesh is half alive - glands, membranes, tendril pipes, the Lung, the Heart - and flesh needs red cells
the Hollow cannot make. Three concentric rings of dark green glass tube counter-rotate over a reclined woman; her blood
circles in them and separates into a red outer band and a straw-gold inner one; the packed cells are kept, the plasma
and a saline wash go back into her. Red veins carry the cells through the walls to every living device - every glowing
vein in the factory carries women's blood - and a bank keeps a reserve the Orchard gives back to drained donors. It
competes with the Harvest Frame, the Spinneret, the Thorn's press, the Bellows and the Bloom for the same women.

## Where and how

* **Place:** deck 2 (the Sanguine Works): the Sanguine Hall, in a row under a catwalk beside the Harvest Frames on the
  belt.
* **Places and pose:** 1, reclined (35 degrees on a bone couch, a line in each inner elbow through the sleeve).
* **Tended by:** Wrights (rebalance, restart - hive-only), Drones (flasks), Keepers, the Cantor (who donates where).

## What it never does

Needle lines only; only the bowl's 250 ml is ever outside her, rinsed back on any stop or power loss; the draw stops at
a haemoglobin floor, blood loss 0.12, consciousness 0.6 or heart rate 130, and at the session cap; only a rested, fed
donor.

## The row

| | |
|---|---|
| block | 497 `hdev_orrery` "Haem Orrery", carpet, light 5 |
| decks, halls | 2: `sanguine` |
| tier | A |
| places | 1, pose `orrery` |
| release | "Open the bands" |
| power | 0.02 a place at work, let go third when a deck runs short |
| makes a game hour | haem 0.58 |
| uses a game hour | salt 0.01; heat 0.01 |
| holds | adds room for haem 6; a tray of haem 3 |
| wanted most by | the harvest doctrine |

How the rates are read: 1 unit is 100 ml of packed cells.

The tile's state (`tile.st`), each key with the least change worth a push (0: any change):

| key | step | what it says |
|---|---|---|
| `sp` | 0.05 | the rings' speed, 0..1 |
| `bowl` | 0.05 | the bowl, 0..1 |
| `tilt` | 0.1 | the rings' tilt, 0..1 |
| `cw` | 0 | the counterweight shifted |
| `fl` | 1 | flasks full, 0..4 |

Its files: `sentient/hollow/kspec/orrery.py`, `sentient/hollow/dev_orrery.py`, `sentient/hollow/klines/orrery.py`,
`web/js/hollow/kind_orrery.js`, `web/js/hollow/pose_orrery.js`, `tests/kinds/orrery.py`. The design: plan.md WP-D4.1,
controls.md 4.2.1, client_arch.md 6.13, integration.md 2.1-2.3 (docs/factory-design/design/).
