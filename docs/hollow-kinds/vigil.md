# Vigil Lantern (`vigil`)

Status: planned, wave D2 (WP-D2.6). Its row (`sentient/hollow/kspec/vigil.py`) is a stub with `live=False`: no hive
builds one, and its modules hold only the bones every kind starts from. The package that builds the kind replaces this
page with how it works.

The Hollow call it Ithirn-Esk, "the lamp that sees".

## What it is

A cylinder of dark green glass at a junction, and a woman standing in it. A net of filaments over her sleeves turns her
into the hall's lamp, and a ring of small lenses above shows the Cantor what she sees.

The factory's lamps and its eyes in one glass. The deep decks have no day; the Hollow see by lumen-light and cannot read
human faces or intent. A woman stands in a man-high cylinder of dark green glass at a junction; a net of glowing
filaments resting over her sleeves and shoulders turns her bioelectric field into light - a steady 11 when calm, 7
asleep, 6 in despair, a flicker of 8-14 with fear or hope - and an amber lens-hood ringed with tiny wet lenses relays
what she sees up a glossy black optic stalk along the ceiling to the Cantor's dais 3-6 s later. The light costs the grid
nothing: when the power fails the halls are lit only by women in glass. The hive sees only what she lets it: she can
hide an intruder by averting her eyes, guide one with a slide of her gaze, or betray one with a flare of hope she cannot
help.

## Where and how

* **Place:** every deck: in pairs along each Long Throat (about every 8 blocks), at stair heads, Throatway stations and
  seal-door junctions, the gate and the pad (6/10/14 by size).
* **It may also grow** in an empty alcove of the lower decks (`ring_alcove_*`, `root_alcove_*`) when the hive gives
  itself a new machine.
* **Places and pose:** 1, standing (wrists in soft bands at her sides, a ribbed rest behind her head; a perch tilts in
  behind her when she tires).
* **Tended by:** Sentinels (answer her sightings, patrol the Long Throats), Keepers (shift rotation), Wrights (stalks,
  glass), the Cantor (reads the relay).

## What it never does

Nothing pierces: the filaments rest over her clothes; the perch takes her weight when she tires; a blink-rest (the hood
dims 60 s every game hour); her light goes dark at energy 0.15 or eye strain 0.6; shifts at most 8 game hours and she is
never kept awake - dozing only blinds the relay.

## The row

| | |
|---|---|
| block | 516 `hdev_vigil` "Vigil Lantern", carpet, light 6 |
| decks, halls | 0, 1, 2, 3: `courtyard`, `vestibule`, `spoke1_w`, `spoke1_s`, `spoke_d2_n`, `spoke_d2_e`, `spoke_d2_s`, `spoke_d2_w`, `spoke_d3_n`, `spoke_d3_e`, `spoke_d3_s`, `spoke_d3_w` |
| tier | A |
| places | 1, pose `vigil` |
| release | "Open the glass" |
| power | draws none |
| makes a game hour | light 1, seen 0.1, lumen 0.125 |
| uses a game hour | water 0.005; heat 0.002 |
| holds | a tray of lumen 1 |

How the rates are read: her light; the water is her spout's.

The tile's state (`tile.st`), each key with the least change worth a push (0: any change):

| key | step | what it says |
|---|---|---|
| `lt` | 0.5 | her light, 6..14 |
| `fl` | 0.1 | its flicker, 0..1 |
| `rel` | 0 | the relay: 0 sending, 1 averted, 2 blind |
| `perch` | 0 | the perch down |
| `shade` | 0 | shaded |
| `hood` | 0 | the hood lowered |
| `loop` | 0 | a kept picture looped |
| `open` | 0 | the glass open |
| `gd` | 0 | the way she guides, -1, 0, +1 |
| `clue` | 0 | the lens rings |

Its files: `sentient/hollow/kspec/vigil.py`, `sentient/hollow/dev_vigil.py`, `sentient/hollow/klines/vigil.py`,
`web/js/hollow/kind_vigil.js`, `web/js/hollow/pose_vigil.js`, `tests/kinds/vigil.py`. The design: plan.md WP-D2.6,
controls.md 4.3.10, client_arch.md 6.32, integration.md 2.1-2.3 (docs/factory-design/design/).
