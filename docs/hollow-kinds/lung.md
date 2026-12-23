# Choir Lung (`lung`)

Status: planned, wave D1 (WP-D1.2). Its row (`sentient/hollow/kspec/lung.py`) is a stub with `live=False`: no hive
builds one, and its modules hold only the bones every kind starts from. The package that builds the kind replaces this
page with how it works.

The Hollow call it Azuul-Ohm, "the lung of the choir".

## What it is

Two huge sacs of grey membrane in a cage of black ribs, breathing in the middle of the hive. Six pacers recline round
its foot, and the hive's belts and pumps keep time with their breath.

The factory's breath. A pair of huge sacs of veined grey membrane in a cage of black ribs rises and falls in the column;
six pacers recline in a ring of throne-like seats round its foot, masks on ribbed tracheal hoses, breathing with it. A
factory's pumps, belts and glands must move in one rhythm or they fight, and the Hollow found no steadier clock than
calm human breath: the pacers' calm and synchrony set the pace of every device (rhythm). Their breath, caught in the
sacs, pressurises the pneumatic main the Throatways run on (pneuma); the spent breath, warm and wet, is blown through
the vine beds and the pods swell faster - the herd's breath feeds the herd. The breath strike - all of them breaking
rhythm together - is the hive's most visible collective resistance: the factory stutters, and the Cantor learns who
started it.

## Where and how

* **Place:** deck 1 (the Fold): the Breath Hall at the Vital Column's head: the lung hangs in the column, seen through
  railed grates from every landing; its pacers' ring sits on the deck-1 landing, Nutrient Vine beds round its foot.
* **Places and pose:** 6, reclined (deep throne-seats, a breathing mask over nose and mouth on a hose, soft pulse-cuffs
  at the wrists).
* **Tended by:** the Cantor (chooses pacers by calm), Wrights (free a stilled lung), Keepers.

## What it never does

The mask follows her natural breath and never sets its pace or adds resistance - the lung's rhythm is their own calm and
synchrony; it lifts at fear 0.6 or nausea 0.4; SpO2 floor 94 with a relief valve; sessions at most 8 game hours; the
breath pulse on the ceilings stays a slow, smoothed glow.

## The row

| | |
|---|---|
| block | 496 `hdev_lung` "Choir Lung", chair, light 5 |
| decks, halls | 1: `landing_d1` |
| tier | A |
| places | 6, pose `lung` |
| release | "Open her cuffs" |
| power | 0.004 a place at work + 0.004 idle, let go fourth when a deck runs short |
| makes a game hour | pneuma 0.042, rhythm 0.1 |
| uses a game hour | water 0.05 |
| wanted most by | the transport and choir doctrines |

How the rates are read: a pacer.

The tile's state (`tile.st`), each key with the least change worth a push (0: any change):

| key | step | what it says |
|---|---|---|
| `ph` | 0.05 | the breath's phase at the push |
| `per` | 0.5 | its period, 6..14 s |
| `rh` | 0.05 | the rhythm, 0..1 |
| `pn` | 0.05 | pneuma, 0..1 |
| `mask` | 0 | masks worn (6 bits) |
| `still` | 0 | stilled |
| `ease` | 0 | the factory's clock slowed |
| `stut` | 0 | stutters (a counter) |

Its files: `sentient/hollow/kspec/lung.py`, `sentient/hollow/dev_lung.py`, `sentient/hollow/klines/lung.py`,
`web/js/hollow/kind_lung.js`, `web/js/hollow/pose_lung.js`, `tests/kinds/lung.py`. The design: plan.md WP-D1.2,
controls.md 4.1.12, client_arch.md 6.12, integration.md 2.1-2.3 (docs/factory-design/design/).
