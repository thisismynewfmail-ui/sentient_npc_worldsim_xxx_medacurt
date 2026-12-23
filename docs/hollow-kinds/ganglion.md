# Ganglion (`ganglion`)

The Hollow call it Sseitesh-Esk, "where the will passes".

## What it is

A knot of the hive's nerve-trunk, nearly two metres through, clenched in the alcove's roof, with a narrow seat of bone grown under
it. The hive's own tissue is too slow to clean its signal, so every order of the deck passes through the mind of the woman in the
seat: she hears the hive think, and the Thrall Crowns hold by her.

It is one organism. Two black roots climb out of the floor into the knot, a spine grips it from behind with three pairs of ribs,
six black scutes close over it like a hand, and the light shows between them. A tail of the same spine comes up under her and spreads
into the pan she sits on. Ten soft threads hang from the brow and rest on her hair. The orders leave by four trunks, black
hide in rings of cartilage, slit along the side, that arch out over its shoulders and into the roof. Under the cap on its brow
sits the core: a cut body of black glass, tied into the tangle by threads of light.

What can be read off it from across the hall:

| seen | true |
|---|---|
| how bright the filaments are, how fast the beads run in them and out along the trunks | the deck's nerve |
| green, white, red-violet, amber | she is calm, afraid, angry, hopeful |
| the light falters | little of it gets through her true |
| a front of light running up the roots, over the knot, down to the plates and out by the trunks, while she turns her head | an order is passing through her |
| a second line of light over the outside of the knot, the knot itself dim | the junction is shunted: the orders go round her |
| cap swung off the black core, everything dark; then the rod down on it | the knot is bare; grounded |
| cables hang still | the crown is damped |
| the threads hang in loops under the brow | they are lifted, or nobody sits there |
| all dark and still | no power |
| all dark but for a last ember in the core | switched off, the trunk still alive |
| the sac sunken, two scutes and two trunks hanging loose | broken |

## Where and how

* **Place:** decks 1, 2, 3: `landing_d1`, `shelf_s`, `landing_d2`, `sanguine`, `landing_d3`, `galley_hall`, `coil_hall`. It may also
  grow in a spare alcove.
* **Places and pose:** one, `ganglion`: seated upright, palms on two plates beside her knees, both soles on three ribs. Two files
  of small scutes stand a hand behind her shoulder blades.
* **Who is chosen:** by `med.grade.nerve`, then `med.grade.mind`. Kept out: strain 0.3 or more, plasma over 0.25, energy under 0.7.
* **Session:** at most 8 game hours, or until her nerve strain reaches 0.6. She goes on to the shelf ward or the somnarium.

## What it makes and what it costs her

| | |
|---|---|
| the deck's nerve | the mean over its working knots of alertness x (1 - noise); 0.5 when none carries anything or every knot is broken |
| the noise | her strain, half the damping of the crown, 0.35 of her will to scream, 0.1 of her will to tap |
| nerve strain, a game hour | 0.075, less by the damping; it falls 0.3 an hour while the signal goes round her |
| energy, a game hour | 0.06 |
| her headache | grows with the strain, never past 0.25 |

At the mark of 0.6 she is done: for the rest of her sitting nothing goes through her, whatever a hand or a Wright does to the
junction. The same holds when her shift is over, while her body is failing and while she is unconscious. A knot that
carries nothing is no part of the deck's mean.

Let go while the player is far away, she comes back into the world as tired as the shift left her, less what the hours since
have rested.

## Her will on the nerve

* **Orders and glimpses.** Every move the hive orders and the hourly roll call pass through her with their words. About every 0.8
  hours of true signal she sees another hall through someone else's eyes; one glimpse in twelve or so shows her a way out.
* **The tap.** An outgoing, hopeful woman slips a sign of her own between two orders: rumours of a strike spread along the trunk.
* **The scream.** An electrical shriek, never a voice. Every knot of the hive feels it. Two knots of one deck within 20 s: that
  deck's crowns hang slack for a minute, its nerve is at nothing, and the will of every woman walked by a crown there rises once.
  The hive's answer to a scream is rest. However fast the clock runs, one knot shrieks at most once in 12 real seconds. Out of the world both happen at small constant rates.

## Chores

| job | who | when | needs |
|---|---|---|---|
| `restart` | Wright | the cap is off or the rod is on the core | - |
| `rejoin` | Wright | the junction has been shunted for a game hour | - |

Out of the player's sight they are done in the abstract after 3 and 2 hours. A unit's hands go to the core and the junction, never
to her.

## The panel

| verb | class | what it does |
|---|---|---|
| Shunt the junction | care | the signal goes round her; she rests, her strain drains |
| Tap a pattern on her palm plate | care | hope, "together" or "wait"; "together" is a rumour of a strike |
| Damp the crown (dial `damp`) | care | less strain, less fidelity; a Wright's service undoes it |
| Lift the filaments | release | after the shunt (a broken knot needs none) |
| Free her palms | release | after the filaments |
| Free her | release | the three, one after the other |
| Unscrew the cap | sabotage | the plates go dark in two seconds |
| Touch the rod to the core | sabotage | only then: the deck's nerve is at nothing for a game hour, until the rod is lifted |
| the overload | sabotage | breaks it |

**Looks:** the nerve's glow (Hive, Ice): the plates, the threads, the cables and the outer vein. The inside keeps the colour of what
she feels.

## Her mind

Modes: `relay`, `tap`, `scream`, `drift` (dozing; the nerve gets noisy, nothing wakes her), `fear`,
`despair`; and when nothing passes through her (shunted, dark, spent) `hush` (alone in her own head) or `shaken` (afraid in the
silence): then she neither recites orders nor screams, and she cannot tap. Events: `order`,
`glimpse`, `scream`, `tap`, `eased` (the shunt), `dark`. Lines: `ganglion.<mode or event>`.

## The tile's state

| key | step | what it says |
|---|---|---|
| `nv` | 0.05 | the deck's nerve, 0..1 |
| `fe` | any | 0 calm, 1 fear, 2 anger, 3 hope |
| `fid` | 0.1 | what she carries true, 0..1 |
| `sh` | any | 1: shunted |
| `gnd` | any | 1: the cap is off; 2: the rod is on the core |
| `sig` | any | counts the orders that pass through her, 0..99 and round again (at most one in 4 real seconds) |
| `damp` | any | how far the crown is damped, 0..1 |

The hold carries `nz` (her strain against the mark) and `fl` (1: the threads rest on her). The effect `hollow_scream` floods the knot
with light for three seconds. Sound: a deep hum, and a dry crackle that thickens with the nerve.

## What it never does

The threads rest on her hair and pierce nothing. She is never kept awake, and she can faint. A shift is at most 8 game hours. The
grounding runs through the knot's own rod after the plates have gone dark, never through her.

Block 517 `hdev_ganglion`. Power 0.01 a place, let go third. Files: `sentient/hollow/kspec/ganglion.py`, `dev_ganglion.py`,
`klines/ganglion.py`, `web/js/hollow/kind_ganglion.js`, `pose_ganglion.js`. Tests: `tests/kinds/ganglion.py`.
