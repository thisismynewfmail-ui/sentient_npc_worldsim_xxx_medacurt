# Somnarium (`somnarium`)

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

* **Place:** deck 3 (the Engine Deck): the Night Ward beside the engine halls.
* **Beds:** four in a row, two metres apart along the device's left, heads over the anchor's row of cells. She lies on her back in
  her clothes, arms at her sides, her head in an open ring of bone, on straps of hide. A band arches over her shins, higher over a
  skirt, and a claw bends over each sleeve; they rise and lean back when she is woken.
* **Tended by:** a Keeper (`wake`: before the bell those whose night it ends are called up and led off, and at any hour the rested
  who are on no roster) and a Wright (`restart`: the
  canopy lit again, the clock hung straight). Both work at the rail or the clock, never on her. With nobody near to see, the
  chores are done a quarter of an hour and three hours later.

## How she sleeps

Sleep is a function of the clock seconds she has slept (`stage_at`), so a night is the same whether anybody watches it or not:

* 12 clock seconds to drop off, sooner under a dimmed canopy; then cycles of 75 seconds (an hour and a half of game time): light
  sleep, deep sleep, a dream. Through the night deep sleep shrinks (0.55 of a cycle to 0.15) and dreams lengthen (0.15 to 0.5).
* A dream is made of one of her own memories: the best of them, or, when her fear is over the mark, the worst. Then she
  starts up awake, once a night at most (a hand laid on her rail before it keeps that one dream from turning), and a neighbour in light sleep stirs; one in deep sleep does not.
* What she dreams stays with her as "I dreamed of it again": one dream a night, the last three at most, each of something else. They
  never crowd out her own memories. However fast the clock runs she speaks of a dream no oftener than every 25 real seconds,
  and a nightmare comes no oftener than every 90, so that sleep calms a frightened woman at any speed.
* A worried woman lies awake. Awake she gets six tenths of the energy, can hear a voice or a tap, and can whisper to the next bed.
* Woken, she takes 20 clock seconds to come up. The bands lift only for a woman who is awake.

What an hour gives back at full strength: energy +0.3 net of living, strain -0.06, stress -0.04. A dark or stopped canopy gives half: it is
still a bed. Dimming takes stress off up to half as fast again, warmth takes strain off up to a quarter faster.

A woman on no roster who is rested needs the bed no longer (strain under 0.2 and energy over 0.85; out of the world, where nobody
reads her energy, strain under 0.2 and so much sleep that she would be fresh had she come with none). A Keeper calls her up and
leads her to the shelves or a berth as soon as one is free, and no more women than there are places; until then nobody wakes
her for nothing. The Cantor's plan has an exit of its own for her (strain under 0.1 out of the world). Whom it sends in, and
where that exit leads, is its business: when the holding places are full it may still choose another row of beds.

## The shift clock

The hive's one clock (`eco["shift"]`, alloc.rosters) hangs between the first two beds. Three groups, A, B and C, eight game hours a
shift: in shift n the group n % 3 works and the group (n - 1) % 3, which worked the shift before, sleeps here.

In the last 75 clock seconds before the bell a Keeper wakes whoever's night it ends and leads her to a holding place, so that those who
come off the line find their beds. The bell wakes any who are left; the log names the groups it really woke. Cut, the clock's
hand drops at once and stays down: no rosters, no bell, nobody called up, and the Cantor fills the labour lines by single orders
until a Wright mends it.

## The panel

| tab | what is on it |
|---|---|
| Held | her stage and its history, her night, this cycle, breath, energy, strain, her shift; ease her bands, a hand on the rail, speak, tap; free her: wake, wait, lift the bands; or lift every band in the row; or stop the row and open it all |
| Machine | the canopy's strength, depth of sleep bed by bed, dials `dim` (toward darker) and `warm` (up to 36.9), what an hour gives back |
| Hive | the clock and its bell, the rosters, beds free, how many are due to be called; cut the shift clock |
| Looks | the threads' colour and sway, the breath of the ward |

There is nothing to loot. The hive's own verbs are `restart` and `retune`.

## What one sees

One great spine, dark, with a pale crest. It comes up out of the floor at one end of the row, arches over it, highest in the
middle (three and a half metres), and dives into the floor at the other end, holding on there with claws. Long ribs curve from it
to both sides. A root of it runs along the floor under the row; from that root three legs of bone rise into each bed and split
into its ribs. A bed is an open cradle: seven pairs of thin ribs, bone and chitin, no two of a height, curving up along both sides
and never over her; a spine of its own beneath; a pad of hide that sags in folds from rib to rib; an open ring for her head.

Over each head a crown of glass threads gathers down from the spine and ends a quarter of a metre above the brow, never nearer.
It has four lights, plain from the hall's door:

| over the bed | light |
|---|---|
| asleep | a steady blue, brightest in deep sleep; through it thread after thread lights up from her side to the spine, strong and quick in a dream, faint and slow otherwise |
| awake, uneasy | low, dull, trembling out of step |
| being woken | steady and warm in colour, the crown drawn half-way up out of her way |
| empty | drawn up high and dark; the blanket lies folded on the pad, the lamps under the bed's edge are low: it waits |

What climbs from a sleeper does not stop there. It runs along the spine, light by light, past the empty beds to the next sleeper,
whose own crown brightens as it arrives. From the last of the row it runs down into the floor: that is where the ward's work
goes, a night's dreams into the hive.

Between the first two beds hangs the clock, a broken ring of claws; its hand is `sh`, and hangs dead when `cut` is 1. The slits
under the beds' edges are `warm`; `dim` and failing power darken the threads. Without power, or stopped, nothing moves and nothing
runs. Seen from afar the row is as bright as its sleepers sleep. When she lies down the blanket is pushed over the foot end.

How she lies tells her state: asleep she is still, dreaming one forearm has crept onto her middle, awake she looks about, afraid
both forearms are drawn up and her head lifted, sad she lies turned away, whispering she looks to the neighbour who is awake,
waking her head comes up.

## In her head

Modes: `sleep`, `dream`, `wake`, `drift`, `lie_awake`, `whisper`. Events: `woken`, `shift` (the bell that means hers), `dreaming`,
`nightmare`, `stirred` (the woman beside her cried out), `phrase`.

## What it never does

No sedation; no verb lengthens her stay; nothing here harms her.

## The row

| | |
|---|---|
| block | 590 `hdev_somnarium` "Somnarium", carpet, light 4 |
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
| `cut` | 0 | the shift clock is cut (0, 1) |

Its files: `sentient/hollow/kspec/somnarium.py`, `sentient/hollow/dev_somnarium.py`,
`sentient/hollow/klines/somnarium.py`, `web/js/hollow/kind_somnarium.js`, `web/js/hollow/pose_somnarium.js`,
`tests/kinds/somnarium.py`. The design: plan.md WP-D2.2, controls.md 4.3.6, client_arch.md 6.28, integration.md 2.1-2.3
(docs/factory-design/design/).
