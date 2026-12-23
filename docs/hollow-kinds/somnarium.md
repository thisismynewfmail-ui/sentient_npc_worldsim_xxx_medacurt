# Somnarium (`somnarium`)

Status: planned, wave D2 (WP-D2.2). Its row (`sentient/hollow/kspec/somnarium.py`) is a stub with `live=False`: no hive
builds one, and its modules hold only the bones every kind starts from. The package that builds the kind replaces this
page with how it works.

The Hollow call it Morahnn-Ithe, "the shut eye".

## What it is

Four beds under a canopy of glass filaments pulsing at the pace of sleep. Workers off their shift lie here and sleep
naturally, and are woken gently, on the hive's own clock.

The engine halls run day and night, and their workers need sleep, not the cradle's drugged hush. Under a canopy of glass
filaments pulsing slowly at sleep rhythm, workers off the stair, the oars, the beam, the string and the wheel lie in
rows and sleep deep and natural, and are woken gently on the hive's own clock - three shifts of eight game hours - into
the Cantor's staffing. The shift change is the factory's visible heartbeat: Keepers and the Carillon's 'to sleep' and
'to work' move whole shifts at once.

## Where and how

* **Place:** deck 3 (the Engine Deck): the Night Ward beside the engine halls (rows of four under one canopy).
* **Places and pose:** 4, lying (supine, arms at her sides, light membrane bands over the shins and upper arms, the head
  in a cushioned rest).
* **Tended by:** Keepers, the Cantor (the shift clock).

## What it never does

No sedation - natural sleep, woken gently; no verb lengthens her stay.

## The row

| | |
|---|---|
| block | 512 `hdev_somnarium` "Somnarium", carpet, light 4 |
| decks, halls | 3: `night_ward` |
| tier | A |
| places | 4, pose `somnarium`; not counted as room for captives |
| release | "Lift the bands" |
| power | 0.005 a place at work, let go last (care) when a deck runs short |
| makes a game hour | nothing |
| uses a game hour | nothing; heat 0.004 |

The tile's state (`tile.st`), each key with the least change worth a push (0: any change):

| key | step | what it says |
|---|---|---|
| `stage` | 0 | each bed's stage of sleep, four digits 0..3 |
| `dim` | 0.25 | the lamps dimmed, 0..1 |
| `warm` | 0.25 | the beds' warmth, 0..1 |
| `sh` | 0.05 | the shift clock, 0..1 |
| `wake` | 0 | beds being woken (4 bits) |

Its files: `sentient/hollow/kspec/somnarium.py`, `sentient/hollow/dev_somnarium.py`,
`sentient/hollow/klines/somnarium.py`, `web/js/hollow/kind_somnarium.js`, `web/js/hollow/pose_somnarium.js`,
`tests/kinds/somnarium.py`. The design: plan.md WP-D2.2, controls.md 4.3.6, client_arch.md 6.28, integration.md 2.1-2.3
(docs/factory-design/design/).
