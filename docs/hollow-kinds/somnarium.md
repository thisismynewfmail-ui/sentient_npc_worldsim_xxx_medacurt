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
  her clothes, arms at her sides. A band over both shins and a claw over each sleeve rest on her; they rise and spread on
  their roots when she is woken.
* **Tended by:** a Keeper (`wake`: the coming shift is called up in the last game hour before the bell) and a Wright (`restart`: the
  canopy lit again, the clock hung straight). Both work at the rail or the clock, never on her. With nobody near to see, the
  chores are done an hour and three hours later.

## How she sleeps

Sleep is a function of the clock seconds she has slept (`stage_at`), so a night is the same whether anybody watches it or not:

* 12 clock seconds to drop off, sooner under a dimmed canopy; then cycles of 75 seconds (an hour and a half of game time): light
  sleep, deep sleep, a dream. Through the night deep sleep shrinks (0.55 of a cycle to 0.15) and dreams lengthen (0.15 to 0.5).
* A dream is made of one of her own memories: the best of them, or, when her fear is over the mark, the worst. Then she
  starts up awake (a hand laid on her rail before it keeps that one dream from turning), and a neighbour in light sleep stirs; one in deep sleep does not.
* A worried woman lies awake. Awake she gets six tenths of the energy, can hear a voice or a tap, and can whisper to the next bed.
* Woken, she takes 20 clock seconds to come up. The bands lift only for a woman who is awake.

What an hour gives back at full strength: energy +0.3 net of living, strain -0.06, stress -0.04. A dark or stopped canopy gives half: it is
still a bed. Dimming takes stress off up to half as fast again, warmth takes strain off up to a quarter faster. A woman who is rested (strain
under 0.2, and energy over 0.85 or six hours held) is moved to the shelves unless a roster has her.

## The shift clock

The hive's one clock (`eco["shift"]`, alloc.rosters) hangs in the middle of the row. Three groups, A, B and C, eight game hours each: at the bell those who come off the
line get a bed here, and those whose turn it is go to work. Cut, its hand drops and stays down: no rosters, no bell, nobody
called up, and the Cantor fills the labour lines by single orders until a Wright mends it.

## The panel

| tab | what is on it |
|---|---|
| Held | her stage and its history, her night, this cycle, breath, energy, strain, her shift; ease her bands, a hand on the rail, speak, tap; free her: wake, wait, lift the bands |
| Machine | the canopy's strength, depth of sleep bed by bed, dials `dim` (toward darker) and `warm` (up to 36.9), what an hour gives back |
| Hive | the clock and its bell, the rosters, beds free, how many are due to be called; cut the shift clock |
| Looks | the threads' colour and sway, the breath of the ward |

There is nothing to loot. The hive's own verbs are `restart` and `retune`.

## What one sees

A leaning spine rooted behind the far beds bends low over the row and forks; from its ribs hangs a fringe of glass threads, never
within half a metre of a face. The threads over a bed show that sleeper: faint awake, brightest in deep sleep, rising and falling one bed after
another. The hand of the clock is `sh`; the seam under the rails is `warm`; `dim` and failing power darken the threads.

## In her head

Modes: `sleep`, `dream`, `wake`, `drift`, `lie_awake`, `whisper`. Events: `woken`, `shift` (the bell that means hers), `dreaming`,
`nightmare`, `stirred` (the woman beside her cried out), `phrase`.

## What it never does

No sedation; no verb lengthens her stay; nothing here harms her.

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
