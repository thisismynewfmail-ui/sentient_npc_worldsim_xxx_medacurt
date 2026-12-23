# Mending Arbour (`arbour`)

Status: built (WP-D2.5), `live=True`.

The Hollow call it Thovaul-Ulm, "the knitting lattice".

## What it is

An arbour grown from a ribcage over a sloped board. Its jointed fingers of bone set a broken limb, close a splint of
amber resin round it and dress wounds in clot-silk, while a captive with healing hands stands by to help.

A broken arm cannot work a loom. The cocoons' leached bones break, recaptured women come in hurt, stock falls in the
halls. An arbour grown from a ribcage arches over a sloped board; from it hang five jointed fingers of bone on
tendons - a surgeon's hands made of finger-bones - that set a break and close an external splint cage of glowing amber
callus-resin (geode dust set with ichor), dress wounds with clot-silk and stolen bandages, and feed the bone. At its
side a captive with healing skill stands at the board: the lattice watches her hands, her care mends faster, and the
hive learns medicine - the one place where one captive tends another. It closes the Lithic Cocoon's loop (the cocoon
leaches bone; its geodes mend it) and returns broken workers to the halls: gentle machine hands mending a woman so she
can be used again.

## Where and how

* **Place:** deck 2 (the Sanguine Works): the Recovery Wing, the Mending Row (alcoves along a ward).
* **It may also grow** in an empty alcove of the lower decks (`ring_alcove_*`, `root_alcove_*`) when the hive gives
  itself a new machine.
* **Places and pose:** 2, reclined (the patient on a sloped board, head raised 20 degrees, the injured limb in the
  cage); working at a station (the healer, standing at the board).
* **Tended by:** Keepers (bring the injured), Wrights (resin), Drones (dressings from the vaults), the Cantor (routes
  healers).

## How it mends

One woman lies on the board, one captive with healing hands may stand beside it. The arbour takes one limb at a time, the
worst first (`dev_arbour.advance`, one closed form for the world and for a far hive):

1. **Dress.** An open wound is bound with one roll of clot-silk from the tray: the bleeding falls to a fifth and infection
   goes down by 0.08 a game hour. With no silk the wound waits, and a Drone is asked for some.
2. **Feel, then set.** The five fingers feel along the bone, then draw the break straight. This is the one bad moment: an
   ache of 0.3, halved when the player lines up the two rings of `Guide the set`. The cage carries the same two rings, lit
   on the limb, so the answer can be seen on the machine. The sap keeps her drowsy, never above 0.3.
3. **Cast.** The bare ribs of the cage close and the bone begins to knit at half speed. A Wright pours the resin (one geode,
   10 ml of ichor; unseen after a game hour): the cage fills with amber and the bone knits at the full rate.
4. **Knit.** 0.133 a game hour, times the hive's economy rate (which has its learned hands in it), times 1 + 0.5 x the
   hive's medicine, times 1.3 when a stolen medicine was spent on the break. At 0.8 the bone holds, about six game hours
   after the resin is hard. A mend half done goes with her (`med.inj`) and goes on from there.
5. **Mended.** The cage opens and the Cantor is asked to move her on to a niche.

Injuries of the trunk are never touched: the board gives them rest.

**The healer** stands for at most 4 game hours, or until her strain is 0.4. While she works on a patient the hive learns
medicine, 0.02 a game hour. She may hide her craft (`hide`): the hive then learns 0.7 less of it, and her patient mends just
as fast. She frightens nobody and is bound by nothing; a woman with a hurt of her own is sent to a bed.

The arbour asks for the injured itself, once a game hour: the worst hurt captive the hive holds, then a pair of rested hands.

## What the player can do

| | |
|---|---|
| guide the set | the two rings: a good match halves the ache |
| give the draught | a stolen medicine from the vaults eases her pain |
| warm the board, speak to her | small kindnesses |
| ease the cage | the pressure down to half; it only turns down |
| tap the ribs | hope, together, wait: a word she feels through the bone |
| take a splint, take clot-silk | from the trays, while there is any |
| loosen the bands, lift the fingers, open the cage | the release, in that order; the healer needs none of it |
| override | opens the arbour by force; the alarm knows |

## What the model shows

A ribcage lying along its alcove: a spine out of the floor at her head, four pairs of ribs rooted in the floor and tied to a
long bone at the bottom, which is the board. The machine stands one cell in front of its anchor.

* **The fingers** hang folded beside her; one rests on the cage while the bone knits; all five work round the limb while it
  is set. With a healer there they slow down and two of them wait over her hands.
* **The cage** closes round the limb in `lim`, open on the side of her other leg; `cg` closes it, amber fills it when the
  resin is hard, and `knit` lights the amber (and the beacon seen from far off).
* **The sap** in the two middle ribs follows the deck's power. The Looks' `Resin glow` colours it and the amber.

## What it never does

External splints and dressings only - nothing cuts, nothing is set into the body; limbs only, never the chest or hips
(ribs get rest and back support); sedation never above 0.3; cage pressure capped; the healer's place can only heal.

## The row

| | |
|---|---|
| block | 503 `hdev_arbour` "Mending Arbour", carpet, light 5 |
| decks, halls | 2: `recovery` |
| tier | A |
| places | 2, pose `arbour`, `healer`; not counted as room for captives |
| release | "Open the cage" |
| power | 0.005 a place at work, let go last (care) when a deck runs short |
| teaches the hive | medicine (knowledge) 0.02 a game hour, with a healer at work |
| uses by the event | geodes 1 and ichor 10 a cast, clotsilk 1 a dressing, medicine 1 a break (when there is one); heat 0.01 a game hour |
| holds | a tray of medicine 2, clotsilk 4 |

The row's `makes` and `eats` are 0.0: nothing here goes by the hour in the ledger.

The tile's state (`tile.st`), each key with the least change worth a push (0: any change):

| key | step | what it says |
|---|---|---|
| `lim` | 0 | the limb in the cage, 0..4 |
| `knit` | 0.05 | the knitting, 0..1 |
| `cg` | 0.25 | the cage closed, 0..1 |
| `fing` | 0.25 | the fingers at work, 0..1 |
| `clue` | 0 | where the two rings of the set belong |

Its files: `sentient/hollow/kspec/arbour.py`, `sentient/hollow/dev_arbour.py`, `sentient/hollow/klines/arbour.py`,
`web/js/hollow/kind_arbour.js`, `web/js/hollow/pose_arbour.js`, `tests/kinds/arbour.py`. The design: plan.md WP-D2.5,
controls.md 4.2.7, client_arch.md 6.19, integration.md 2.1-2.3 (docs/factory-design/design/).
