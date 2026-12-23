# Replenishment Orchard (`orchard`)

Status: planned, wave D2 (WP-D2.4). Its row (`sentient/hollow/kspec/orchard.py`) is a stub with `live=False`: no hive
builds one, and its modules hold only the bones every kind starts from. The package that builds the kind replaces this
page with how it works.

The Hollow call it Kaeul-Nai, "the refilling grove".

## What it is

A tree of twisted vertebrae over six couches, hung with swollen fruit of grey broth. Each drips through a fine line into
a forearm: here the drained and the starved are filled again, so that they can give again.

Feeding and refilling by vein. Captives refuse the vine's gel until hunger wins; donors off the frames and the Orrery,
workers off long shifts and the sick run dry and cold - and starving, dry stock is damaged stock. A tree of twisted
vertebrae arches over six reclined couches, each branch hanging a swollen translucent fruit of grey broth with an amber
sediment of salt that drips through a glass chamber into a fine line in her inner forearm, while a peristaltic swell
climbs the trunk as the conduit pushes gel up. A drained donor also gets a type-matched transfusion from the haem bank,
so she can give again in half the time. Grimly caring, and social: six women facing in, talking across the ring. With
the cradles and the Somnarium its couches set how fast the whole blood line turns, and the vital floor's releases land
here first.

## Where and how

* **Place:** deck 2 (the Sanguine Works): the Recovery Wing beside the Hush Cradles, by its Throatway station.
* **Places and pose:** 6, reclined (30 degrees in a couch, forearms in soft cuffs, a fine line in the inner forearm).
* **Tended by:** Keepers (bring and take), Drones (gel and salt), the Cantor.

## What it never does

A needle line only; transfusion only to a matched type and never past her full volume; the line seals if she pulls it
and the bruise fades within 2 game hours; the couch never above 38 C; no player verb slows her recovery or keeps her
longer.

## The row

| | |
|---|---|
| block | 502 `hdev_orchard` "Replenishment Orchard", chair, light 4 |
| decks, halls | 2: `recovery` |
| tier | A |
| places | 6, pose `orchard`; not counted as room for captives |
| release | "Open the cuffs" |
| power | 0.005 a place at work + 0.004 idle, let go last (care) when a deck runs short |
| makes a game hour | nothing |
| uses a game hour | gel 0.05, salt 0.005, water 0.1, haem 1; heat 0.004 |
| holds | a tray of gel 6 |

How the rates are read: a couch; haem a transfusion.

The tile's state (`tile.st`), each key with the least change worth a push (0: any change):

| key | step | what it says |
|---|---|---|
| `dr` | 0.25 | [6] each couch's drip, 0..1 |
| `fr` | 0.1 | the fruit, 0..1 |
| `tx` | 0 | transfusing (6 bits) |
| `warm` | 0.25 | the couches' warmth, 0..1 |

Its files: `sentient/hollow/kspec/orchard.py`, `sentient/hollow/dev_orchard.py`, `sentient/hollow/klines/orchard.py`,
`web/js/hollow/kind_orchard.js`, `web/js/hollow/pose_orchard.js`, `tests/kinds/orchard.py`. The design: plan.md WP-D2.4,
controls.md 4.2.6, client_arch.md 6.18, integration.md 2.1-2.3 (docs/factory-design/design/).
