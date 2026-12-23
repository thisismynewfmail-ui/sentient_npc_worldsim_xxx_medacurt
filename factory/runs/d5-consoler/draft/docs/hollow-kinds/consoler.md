# Consoler (`consoler`)

The Hollow call it Nyrehhl-Nai, "the soft one".

## What it is

The hive measured that fear spoils its products (cloudy gems, broken chords, a fluttering heart, escapes) and that a
frightened woman calms beside somebody who sits with her and hums. So it grew the somebody: a figure of warm clouded
resin, set like candle wax over a spine, on a bench two seats wide that is rooted in the wall. It has no face. Amber
light moves in it like blood. One long arm of its own bare bone comes out of the resin and holds a six-fingered hand a
finger's width over the back of hers. Seven glass reeds stand in its throat and hum, and when the hive's Echo Cistern
has kept the voice of someone she loves, they hum in that voice.

She knows exactly what it is. It is warm all the same. That is the whole horror of it: the comfort works.

## Where and how

* **Place:** alcoves of two by two cells on deck 1 (off the Intake Hub, beside the Choir Lung's landing, along the first
  spoke) and in Recovery on deck 2; the hive may also grow one in an empty alcove. One place; block 492.
* **Who is brought:** the frantic (fear 0.6 and over), and a donor, a pacer or the Heart's next woman before their turn:
  her order's `after` says where she goes next, and the panel shows it.
* **How long:** until her fear is under 0.25, or two game hours.

## What it does

| | a game hour, all of it working |
|---|---|
| her fear | -0.15 (never under 0.2 by its doing), her stress -0.10 |
| under the hum, the ward call | hush +0.02, and the call itself learnt +0.02 (`med.calls["ward"]`): the Carillon draws on it |
| for the hive | calm 0.05 on its deck; heat 0.005, power 0.005 |

* **What she does changes it.** Her will has one flag here, `turn`. Turned from it she takes half its comfort and three
  tenths of its call; it draws its hand back, waits ten seconds with the hand in the air, and tries again.
* **The kept voice.** The hum draws one kept voice from the bank and grows it as a reed in its throat (`st.vc` 1). She
  knows the voice within a quarter of a minute: grief, a memory, and a rumour of the ward's that its owner is held here.
  The machine that quiets her has told her where to look.
* **Far from any player** the same rules run in one step (`bg`): her fear out of the world is the record's own.
* **Its power gone, jammed or broken** the reeds die, the resin dims, the arm hangs still.

## The panel

| control | class | what it does | how you know |
|---|---|---|---|
| The call under the hum (dial, 0 to 1) | care | the hush and the call it teaches her, in proportion; turns only down | the learnt gauge stops climbing |
| Change to a plain hum | care | the kept voice goes; half the hush, none of the call | the reeds waver again |
| Silence the hum | care | nothing is taught; 0.35 of the comfort goes with it | the reeds go dark |
| Lift its hand away | care | it does not put it back while she sits here; 0.25 of the comfort | the open hand hangs in the air |
| Seven glass reeds, three stops (lock) | care | a song of hers: up to 0.25 more comfort, the call drowned as far as it is true | the stops of the three long reeds are where the pattern wants them: read them off its throat |
| Say something through it (five phrases) | care | your words in its voice | the reeds and the head flush violet |
| Open the cuff | release | she stands up | |
| Pack its throat; the throat collar (lock, or a sigil); overload | sabotage | jammed until a Wright clears it; no order finds the seat for two hours | the composite is cut in the plate under the collar |
| Take the voice-reed | loot | one voice-reed; none grows back for six game hours | |
| The light inside it, its hum, its veins, how clouded it is | looks | four settings, four presets | |

No easing ever keeps her longer: before anything that slows it her end is lowered to the finish she had. The hive's own
hand puts eased things back after she has left (a chore, `attune`), and clears a packed throat (`clear`).

## Her mind

Six modes: `rigid`, `turn`, `lean`, `weep`, `listen`, `ask`. Who she is decides: the proud and the stubborn turn away and
pay for it in fear, the tired lean and are ashamed, the curious ask it questions it will never answer. A kept voice wounds
less and fools less each time. Words: `klines/consoler.py`.

## The browser

`kind_consoler.js`, seven draws near and two of its own far in a batch. The seat is at `[-0.1, 0.64, -0.12]` of the
anchor's floor centre (over the anchor's stool; `dev_consoler.body_at` has the same numbers), the figure at x -1.0, her
left. What each part shows is written at the head of the file. The arm, the spine, the cuff and its cord are one skinned
draw of 24 pieces. `pose_consoler.js` poses her: upright, knees together, her left hand on her thigh.

| `tile.st` | step | what it says |
|---|---|---|
| `hum` | 0.1 | the hum, 0..1 |
| `vc` | 0 | 0 its own voice, 1 a kept one |
| `hand` | 0 | 0 lifted, 1 over hers |
| `ph` | 0 | phrases said through it (a counter) |

## What it never does

It never grips and never touches her: the only thing on her is one loose cuff over her right sleeve. Nothing is done to
her body. She may turn from it, and it lets her. Hush fades after release. The player speaks from a fixed list only.

## Tests

`tests/kinds/consoler.py` (run by `tests/test_hollow_kind.py --kind consoler`): the rates near and far, the turn, the
voice and its rumour, every easing's end, the locks read off the tile, sabotage, loot, chores, minds of different women.
