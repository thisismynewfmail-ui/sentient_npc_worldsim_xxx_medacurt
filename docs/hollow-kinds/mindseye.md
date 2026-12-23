# Mind's-Eye Lathe (`mindseye`)

The Hollow call it Vesisk-Ithe, "the slate that imagines for us".

## What it is

The Hollow can only grow what they have grown before. A woman reclines in a tall chair facing a leaning pane of clouded resin in
which three pieces of a broken machine glow. Whiskers rest on the skin at her temples; what her mind makes of the pieces runs down
two long filaments and is drawn on the pane as fine lines. When the plan is whole a Design Slate drops into the tray. Growth and
upgrades are built from slates.

Chair, keel, stem and rack are one spine: rooted behind the pane, bowed over it, running along the floor and up as the chair's back.

## Where and how

* **Place:** deck 3, the Wrights' Studio (`wright_studio`). It may also grow in a spare alcove.
* **Places and pose:** one, `mindseye`: seated, leaned back 0.52 rad, forearms on the rests in soft cuffs, eyes on the pane.
* **Who is chosen:** by `med.grade.mind`, then crafting. Kept out: energy under 0.4, strain 0.45 or more, a head that already aches.
* **Session:** at most 3 game hours. She goes on to the shelf ward, a cradle or a berth when her energy falls under 0.25.

## What it makes and what it costs her

| | |
|---|---|
| the drawing, a game hour | 0.15 x (0.5 + mind) x (1 + 0.3 craft) x the slab's light, x the hive's pace |
| tools | worn at the same pace: one stolen tool a design |
| her headache, a game hour | 0.12 x the slab's glare, never past 0.35; it falls 0.1 an hour whenever nothing is asked of her |
| her overall pain | what that headache adds: about 0.04 an hour, never past 0.12 |
| the tray | one slate; the next plan then waits whole on the pane and asks nothing more |

With no tool in the hoard and none on the shelf nothing is drawn, and nothing aches. What is drawn is, in order: the next planned
upgrade, the next growth in the queue, else the machine the hive misses most.

## The flaw

She can draw false. In the world it is her mind's choice (`ahold.flaw`); out of it 0.05 of her work. The false share of a drawing is
the chance that its slate is a false one. The next machine built or upgraded from a false slate has a fault 2 to 5 days later: the
machine stops, no captive is touched. To see it happen, watch the filaments: one strays off its line and comes back.

## Chores

| job | who | when | needs |
|---|---|---|---|
| `apply` | Wright | an upgrade is planned | a design, a plate |
| `restart` | Wright | the slab is dead | - |
| `tools` | Drone | somebody is seated and the shelf is bare | a stolen tool |
| `collect` | Drone, Wright | a slate lies in the tray | - |

## The panel

| verb | class | what it does |
|---|---|---|
| Let her rest | care | the slab dims for a game hour; her session still ends when it would have |
| Cool her temples | care | 0.05 water, twice a game hour: the headache eases at once |
| Speak to her, Tap the armrest | care | |
| Dim the slab (dial `glare`, 0.4 to 1) | care | less light, less headache, a slower drawing; a Wright's service puts it back |
| Lift the whiskers | release | nothing is drawn for a game hour |
| Open the cuffs | release | after the whiskers |
| Smear the slate | sabotage | the drawing is lost |
| Lead one line astray (lock `frags`) | sabotage | this slate will be a false one |
| Pinch the slab's root | sabotage | the slab is dead until a Wright restarts it |
| the overload | sabotage | breaks it |
| Take a Design Slate, Take back the tool | loot | from the tray; off the shelf |

**The lock's clue** is in the pane: the three pieces light up one after another, then pause. Press them in that order.
**Looks:** slate glow (Hive, Chalk, Ember), scratching.

## Her mind

Modes: `design` (caught up in it), `flaw` (drawing wrong on purpose), `strain` (her head aches), `watch`, `endure`, `panic`, `despair`.
Events: `line` (each quarter of the plan), `slate`, `rest`, `smear`, `dark`. Lines: `mindseye.<mode or event>`, `sight.mindseye`.

## The tile's state

| key | what it says |
|---|---|
| `on` | the slab is lit |
| `des` | how much of the plan is on the pane, 0..1 |
| `rest` | how far it is dimmed, 0..1 |
| `smear` | just smeared |
| `tools` | the tools on the shelf (item keys), or 0 |
| `kind` | the machine being drawn, or 0 |

The hold carries `wh` (the whiskers rest on her) and `fl` (a line strays). Sound: a low hum, and dry scratching while a line is drawn.

## What it never does

The whiskers rest on the skin and pierce nothing. A session is at most 3 game hours, the headache at most 0.35. A unit's hands go to
the pane, the shelf, the tray and the stem, never to her. A flaw is a machine's fault, never a harm to a captive.

Block 513 `hdev_mindseye`. Power 0.02 a place, let go first. Tests: `tests/kinds/mindseye.py`.
