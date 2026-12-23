# Consoler (`consoler`)

The Hollow call it Nyrehhl-Nai, "the soft one".

## What it is

The hive measured that fear spoils its products (cloudy gems, broken chords, a fluttering heart, escapes) and that a
frightened woman calms beside somebody who sits with her and hums. So it grew the somebody: a figure of warm clouded
resin, set like candle wax over a spine, on the back of a plated thing that crouches along the wall. That spine runs on, up
the wall and over the place beside it as a hood of hide and ribs, and down to the floor at her right: she sits inside it.
It has no face; an ember burns where one would be, and amber light moves in it like blood. One long arm of its own bare bone
comes out of the resin and holds a six-fingered hand across the back of hers, a finger's width over it. Seven glass reeds stand in its throat and hum, and when the hive's Echo Cistern
has kept the voice of someone she loves, they hum in that voice.

She knows exactly what it is. It is warm all the same. That is the whole horror of it: the comfort works.

## Where and how

* **Place:** alcoves of two by two cells on deck 1 (off the Intake Hub, beside the Choir Lung's landing, along the first
  spoke) and in Recovery on deck 2; the hive may also grow one in an empty alcove. One place; block 570.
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
  A reed is one woman's voice: for somebody else it goes back to the bank and hers is drawn, or the machine hums in its own.
* **Far from any player** the same rules run in one step (`bg`), and the comfort of those hours is hers when she is back
  (`catch_up`; after an absence too short for one, her first second), exactly as if somebody had been watching. Let out or
  moved on out there, it is kept under her name in the machine (`proc.owed`, the last twelve women) and hers when she is next in
  the world, wherever that is, less a quarter of an hour's worth for every game hour since.
* **Where its calm goes.** A nerve runs from the figure's nape along the inner side of the long spine, over them both, and into
  the floor. A light goes down it as fast as the hive's ledger counts the calm (`st.calm`), and none when none is made: nobody
  there, eased by the vital floor, stopped, jammed, dark. The kept voice stands beside the seven reeds as an eighth, paler one:
  it grows there when the bank gives it up and is gone at a pull (`st.reed`).
* **Her body failing**, or her time over and nowhere to take her: it takes its hand back, falls silent and waits; it gives and
  teaches nothing, and the panel says so.
* **Without power, stopped, jammed or broken** nothing in it moves. Off or without power the reeds die, the ember goes out and
  the arm sinks on the plates between them; jammed, the hand is stuck in the air and one reed burns on where the note caught.

## The panel

| control | class | what it does | how you know |
|---|---|---|---|
| The call under the hum (dial, 0 to 1) | care | the hush and the call it teaches her, in proportion; turns only down | the learnt gauge stops climbing |
| Change to a plain hum | care | the kept voice goes; half the hush, none of the call | the reeds waver again |
| Silence the hum | care | nothing is taught; 0.35 of the comfort goes with it | the reeds go dark |
| Lift its hand away | care | it does not put it back while she sits here; 0.25 of the comfort | the hand goes straight up from hers and hangs open in the air |
| Seven glass reeds, three stops (lock) | care | a song of hers: up to 0.25 more comfort, the call drowned as far as it is true | the stops of the three long reeds are where the pattern wants them: read them off its throat |
| Say something through it (four phrases: help, hold, name, look) | care | your words in its voice | the reeds flush a deep violet |
| Open the cuff | release | she stands up | |
| Pack its throat; the throat collar (lock, or a sigil); overload | sabotage | jammed until a Wright clears it; no order finds the seat for two hours | the composite is cut in the plate under the collar |
| Take the voice-reed | loot | one voice-reed; none grows back for six game hours | the pale reed is gone from its throat |
| The light inside it, its hum, its veins, how clouded it is | looks | four settings, four presets | |

No easing ever keeps her longer: before anything that slows it her end is lowered to the finish she had. The hive's own
hand puts eased things back after she has left (a chore, `attune`), and clears a packed throat (`clear`).

## Her mind

Six modes: `rigid`, `turn`, `lean`, `weep`, `listen`, `ask`. Who she is decides: the proud and the stubborn turn away and
pay for it in fear, the tired lean and are ashamed, the curious ask it questions it will never answer. A kept voice wounds
less and fools less each time. Words: `klines/consoler.py`.

## The browser

`kind_consoler.js`, six draws and about 13,900 triangles near (of the class's 14,000), two draws of its own far in a batch. The seat is at
`[-0.1, 0.9, -0.12]` of the anchor's floor centre (`dev_consoler.body_at` and the pose's `SEAT_H` have the same numbers): a
saddle on a plinth that closes the anchor's block (0.625 high), so high that a long skirt hangs clear of it; the step for her
soles is 0.26 under it; the figure is at x -1.08, her left. Its hand is laid out over her own forearm every frame, 2 cm and
more clear of her sleeve; taken away it follows her arm no longer but rises from where that was, and she has her arm back
when it is clear (a third of a second); a noise that makes her start sends it up before her. What each part shows is written at the head of the file. The arm, the spine, the cuff and its cord are one skinned
draw of 24 pieces. The kind gives no
`in` and no `out` for the loading arms: calm has no weight, and a voice-reed rides no rail (it is not in `logistics.RIDES`); the
machine grows it from the bank. `pose_consoler.js` poses her: upright, knees together, her hands before her.

| `tile.st` | step | what it says |
|---|---|---|
| `hum` | 0.1 | the hum, 0..1 |
| `vc` | 0 | 0 its own voice, 1 a kept one |
| `hand` | 0 | 0 lifted, 1 over hers |
| `ph` | 0 | phrases said through it (a counter) |
| `jam` | 0 | true: its throat is packed (with `on` false) |
| `calm` | 0.1 | the calm it sends into the deck, as a share of the row's |
| `reed` | 0 | 1: a kept voice's reed stands in its throat |

## What it never does

It never grips and never touches her: the only thing on her is one loose cuff over her right sleeve. She may let her shoulder
go toward it; that is hers to choose, and there is air between them still. Nothing is done to
her body. She may turn from it, and it lets her. Hush fades after release. The player speaks from a fixed list only.

## Tests

`tests/kinds/consoler.py` (run by `tests/test_hollow_kind.py --kind consoler`): the rates near and far, the turn, the
voice and its rumour, every easing's end, the comfort of the hours out of the world (still seated, let out, moved on), a failing body, one reed for one voice, a
broken record that heals, the locks read off the tile, sabotage, loot, chores, minds of different women, and, in Node, the real
arm round real women at five heights: no bone of it within a centimetre of her clothes, down, up, on the way and when she
pulls away; and none in them when a noise makes her start.
