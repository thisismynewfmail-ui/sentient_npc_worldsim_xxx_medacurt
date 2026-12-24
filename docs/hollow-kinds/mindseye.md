# Mind's-Eye Lathe (`mindseye`)

The Hollow call it Vesisk-Ithe, "the slate that imagines for us".

## What it is

The Hollow can only grow what they have grown before. A woman reclines facing a leaning slab of pale resin in which three finds lie
in dark beds: a jaw's corner, a rib with its socket, a vertebra. Whiskers rest on the skin at her temples; what her mind makes of
the finds runs down two long filaments and is cut into the slab as fine lines. When the plan is whole a Design Slate drops into the
tray. Growth and upgrades are built from slates.

It is one spine: rooted behind the slab, up its back to a three-fingered claw that grips its top, along the floor, and up again
behind her, where it forks into the two horns that reach round to her temples. Seat, back and rests are dry hide on its ribs. Every
machine of the hive has a figure of its own on the slab, so what is being drawn can be read off it from across the room.

The lines are cuts: when the light goes (no power, the root pinched, a stop) stone, seams and lines go dark, and the drawing can
still be seen as thin dark strokes.

A finished slate parts from the foot of the slab and settles in the dark bed at her right, two claws under its edge. It lies there, a small
leaf of the same stone with a plan scored into it, until somebody lifts it off; an empty bed means there is none to take. Up to four stolen
tools stand on the shelf; its near end is always kept free for the next one, and there a Wright works a slate in, or wakes a dead root.

## Where and how

* **Place:** deck 3, the Wrights' Studio (`wright_studio`). It may also grow in a spare alcove.
* **Places and pose:** one, `mindseye`: seated, leaned back 0.52 rad, forearms level on the rests, three
  soft fingers of hide closed over each as its cuff, both soles on two ribs, eyes on the slab. In a rest her lids and shoulders sink.
* **Who is chosen:** by `med.grade.mind`, then crafting. Kept out: energy under 0.4, strain 0.45 or more, a head that already aches. Out of the world her
  craft counts as none until she has been seen, and her strength as it was when last seen.
* **Session:** at most 3 game hours. She goes on to the shelf ward, a cradle or a berth when her energy falls under 0.25; from then on the slab
  asks nothing of her until she is rested (0.3), in the world or out of it.
  At the session's end the slab goes dim: until a unit lets her up nothing is drawn and no tool is worn.

## What it makes and what it costs her

| | |
|---|---|
| the drawing, a game hour | 0.15 x (0.5 + mind) x (1 + 0.3 craft) x the slab's light, x the hive's pace |
| the row's own numbers | 0.0 for both: the kind books each slate as it drops and each tool as it wears, the settle nothing |
| tools | worn by exactly what is drawn, the shelf's first, then the hoard's: one stolen tool a design |
| her headache, a game hour | 0.12 x the slab's glare, never past 0.35; it falls 0.1 an hour whenever nothing is asked of her |
| her overall pain | what that headache adds: about 0.04 an hour, never past 0.12 |
| the tray | one slate; the next plan then waits whole on the slab and asks nothing more |
| in all | whatever a hand does to the slab (a smear, a slate taken, a rest), she is drawn from no longer than she would have been anyway |

With no tool in the hoard and none on the shelf nothing is drawn, and nothing aches. What is drawn is, in order: the next planned
upgrade, the next growth in the queue, else the machine the hive misses most.

## The flaw

She can draw false. In the world it is her mind's choice (`ahold.flaw`); out of it 0.05 of her work. The false share of a drawing is
the chance that its slate is a false one. A line a player led astray is the player's
doing, never hers. Whoever takes a false slate out of the tray has taken the flaw with it.
The next machine built or upgraded from a false slate has a fault 2 to 5 days later: the
machine stops, no captive is touched. To see it happen, watch the filaments: one strays off its line and comes back.

## Chores

| job | who | when | needs |
|---|---|---|---|
| `apply` | Wright | an upgrade is planned | a design, a plate |
| `restart` | Wright | the slab is dead | - |
| `tools` | Drone | somebody is seated and the shelf is bare | a stolen tool |

A slate in the tray is carried off by the hive's common `collect` job, as from every machine.

## The panel

| verb | class | what it does |
|---|---|---|
| Let her rest | care | the slab dims for a game hour; her session still ends when it would have |
| Cool her brow | care | a dry, cool stone, twice a game hour: the headache eases at once |
| Speak to her, Tap the armrest | care | |
| Dim the slab (dial `glare`, 0.4 to 1) | care | less light, less headache, a slower drawing; a Wright's service puts it back |
| Lift the whiskers | release | nothing is drawn for a game hour |
| Open the cuffs | release | after the whiskers |
| Free her | release | both, one after the other |
| Smear the slate | sabotage | the drawing is lost |
| Lead one line astray (lock `frags`) | sabotage | this slate will be a false one |
| Pinch the slab's root | sabotage | the slab is dead until a Wright restarts it |
| the overload | sabotage | breaks it |
| Take a Design Slate, Take back the tool | loot | from the tray; off the shelf |

**The lock's clue** is in the slab: beside each find stands a glyph, the same as on the panel's three keys. They brighten one after
another, then pause. Press the keys in that order.
**Looks:** slate glow (Hive, Chalk, Ember), seam hue, scratching.

## Her mind

Modes: `design` (caught up in it), `flaw` (drawing wrong on purpose), `strain` (her head aches), `watch`, `endure`, `panic`, `despair`.
Events: `line` (each quarter of the plan), `slate`, `rest`, `smear`, `dark`. Lines: `mindseye.<mode or event>`, `sight.mindseye`.

## The tile's state

| key | what it says |
|---|---|
| `on` | the slab is lit |
| `des` | how much of the plan is on the slab, 0..1 |
| `rest` | how far it is dimmed, 0..1 |
| `smear` | just smeared |
| `tools` | the tools on the shelf (item keys), or 0 |
| `kind` | the machine being drawn, or 0 |
| `tray` | the finished slates in the tray, 0 or 1 |

The hold carries `wh` (the whiskers rest on her; 0 only when a hand has lifted them, never for a rest), `rs` (the slab asks nothing
of her) and `fl` (a line strays). Sound: a low hum, and dry scratching while a line is drawn.

## What it never does

The whiskers rest on the skin and pierce nothing. A session is at most 3 game hours, the headache at most 0.35. A unit's hands go to
the slab, the shelf, the tray and the stem, never to her. A flaw is a machine's fault, never a harm to a captive.

Block 591 `hdev_mindseye`. Power 0.02 a place, let go first. Tests: `tests/kinds/mindseye.py`.
