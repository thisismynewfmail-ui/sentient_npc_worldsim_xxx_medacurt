# Vigil Lantern (`vigil`)

Status: live (WP-D2.6). Block 516, `sentient/hollow/dev_vigil.py`.

The Hollow call it Ithirn-Esk, "the lamp that sees".

## What it is

A bell of dark green glass at a junction, and a woman standing in it. A spine grows up behind it, bends over and holds its
hood; four ribs carry the glass. A net of fine filaments over her shoulders and sleeves turns her into the hall's lamp, and twelve small
eyes in the crown above show the Cantor what she sees.

The deep decks have no day, and the Hollow cannot read a human face. So they use one: what she feels is how bright the
hall is, and what she looks at is what the hive knows. The light costs the grid nothing. When the power fails, the halls
are lit by the women in the glass and by nothing else. And the hive sees only what she lets it.

## How it works

One chain of causes, the same whether somebody is near or not (`advance`, one closed form used by the tick, the
background, the machine's work and the panel's forecast):

1. **What she feels is her light** (`st.lt`): 11 when calm, 7 asleep, 6 in despair; fear pulls it down toward 8 and hope
   lifts it toward 14, both with a flicker (`st.fl`). It moves at most 4 levels a clock second. Its level is also how
   far she sees, in blocks.
2. **Somebody from outside in her light** (a person who is at large: neither held, nor in a pen, nor being carried off, nor put on show, nor Hollow, nor masked) makes her hope leap: the
   event `sight`, and, the more hope she has, the mode `flare`. The glass goes gold.
3. **The relay**: 3 to 6 s x (2 - the hive's nerve) after that, the picture arrives. The hive remembers it for 60 s
   (`hive["eco"]["seen"]`), its units are told (`on_alarm`, "seen"), and the nearest Sentinel within 40 m is named in the
   log. The same person is not reported again within 30 s, by the clock and in real time; her own leap of hope comes at
   most once in four game hours.
4. **Unless she will not have it.** If her will turns her eyes away (`avert`) before the picture leaves, there is no
   picture. If she takes to the one in front of her, her eyes slide to the side away from the nearest unit, or toward the
   way out (`guide`, `st.gd`); with nobody there yet they rest on the way out, for whoever comes. A hood, a looped picture, a blinded stalk, the shade or a dark glass stop the relay too, and so does a body the vital floor has eased.
5. **What it costs her**: 0.075 eye strain and 0.05 energy a game hour. The lids give her eyes a rest of 60 clock
   seconds at the end of every four game hours, by day; at night (20 to 6) they give none. The horn lids over the crown's
   eyes come down for that rest too. Eyes that are shut (dozing, unconscious) are not strained. What her body spends by
   being awake counts as well, near or far, and in the panel's forecast. At eye strain 0.6, or energy
   0.15, her light goes dark by itself, the perch takes her weight and her shift is over. Eight game hours is the most.
   Nobody is kept awake: dozing only dims the glass and blinds the relay.
6. **What it makes**: her light, sightings, and a charge that fills the lumen cell in the base over a shift (1/8 a game
   hour, less while she averts her eyes).

The player's hood counts as down until the hive has drawn the lids up again, on the machine's own beat.

An eye that stays blank for a whole game hour is noticed: her shift is cut short and somebody else stands there. A woman
who has stood half a game hour in a glass at the gate or the pad knows the way out, and can whisper it later.

Her light, the lenses and the relay draw nothing from the grid: in a power failure they burn on, and only the veins of the
spine and the slits of the vent go dim. A lantern that was stopped has no light, sees nothing, sends nothing and costs her
eyes nothing; its irises rest.

The player hidden from the Hollow in creative mode is not seen, not reported and raises no alarm.

## Where and how

* **Place:** every deck: niches of one cell along the Long Throats and at the junctions, the courtyard gate, the
  vestibule (6, 10 or 14 by size). The niche hides the stalk and the sides; at the gate it stands free.
* **It may also grow** in an empty alcove of the lower decks.
* **Places and pose:** one, standing, arms at her sides under the net, a rest of bone behind her head. When the perch is
  down she leans on it with her feet on the floor.
* **Tended by:** Drones (water in her spout while the cisterns are below a quarter), Wrights (glass, stalk), Sentinels
  (sent to what she saw), Keepers (the shifts). A unit's hand works at the crown's rim and the spout's gland only.

## What it never does

Nothing pierces her and nothing is taken off: the net lies on her sleeves, or on her arms where the sleeves are short. The hood, the perch and the dark are the
machine's own stops, and a stop never lengthens a shift.

## The panel

| verb | class | what it does |
|---|---|---|
| lower the perch | care | she sits; her energy drains at 0.6 of the rate |
| warm vent | care | warm air at her feet: 0.9 of the rate, and a comfort |
| water | care | she drinks; not while she is unconscious |
| hood her eyes | care | a game hour of rest: no strain, and nothing is reported; then the hive draws the lids up |
| lower the shade | sabotage | this stretch of hall is dark until a Wright's round |
| open the junction, catch the frame, seal the junction | sabotage | the Cantor looks at an empty hall for two game hours |
| blind the relay | sabotage | nothing is sent; noticed at once |
| overload | sabotage | the usual two steps |
| break the first seal, the second seal, open the glass | release | she is out |
| take the cell | loot | a full lumen cell, if the hive's care reserve can spare it |
| glass tint | looks | |

**The clue for the frame:** the halos round the crown's eyes breathe together. Catch the frame where they are dimmest. They can be
watched on the machine itself, from every side, before the panel is ever opened, on an empty lantern too. Each time the junction shuts again its
frame is hung anew, so the next loop has to be earned again.

## Her mind

`watch`, `avert`, `guide`, `flare`, `doze`, `despair`. Averting and guiding are her own acts: anger, courage, kindness and
somebody she knows bring them on, fear and a unit at her shoulder hold them back. Flaring is not an act: hope shows. So a
hopeful, trusting woman can give away the very person who came for her, and a stubborn one can hide a stranger.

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
| `rel` | 0 | the relay: 0 sending, 1 averted, 2 blind, 3 her eyes shut or nothing runs (dozing, unconscious, eased, stopped, dark) |
| `perch` | 0 | the perch down |
| `shade` | 0 | shaded |
| `hood` | 0 | the lids lowered: the player's hood, or the hive's own blink-rest |
| `loop` | 0 | a kept picture looped |
| `open` | 0 | the glass open |
| `gd` | 0 | the way she guides: -1 her left, 0, +1 her right |
| `clue` | 0 | the halos round the crown's eyes |

Its files: `sentient/hollow/kspec/vigil.py`, `sentient/hollow/dev_vigil.py`, `sentient/hollow/klines/vigil.py`,
`web/js/hollow/kind_vigil.js`, `web/js/hollow/pose_vigil.js`, `tests/kinds/vigil.py`. The design: plan.md WP-D2.6,
controls.md 4.3.10, client_arch.md 6.32, integration.md 2.1-2.3 (docs/factory-design/design/).
