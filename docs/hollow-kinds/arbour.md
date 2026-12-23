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

One woman lies on the board; one captive with healing hands may stand at the step beside it. The arbour takes one limb at a
time: a break already begun first (the nearest to done), then a leg before an arm (`dev_arbour._next`). Everything goes
through `dev_arbour.advance`, one closed form for the world and for a far hive.

1. **Dress.** Open wounds of the limbs come first. A roll of clot-silk from the tray, else from the vaults: the bleeding
   falls to a fifth, infection goes down by 0.08 a game hour. Care is not refused for want of silk: she is dressed at once
   and the vaults owe the roll. The white band stays on the limb (`silk`).
2. **Feel, then set.** The five fingers feel along the limb (10 s), then draw the break straight (20 s). This is the one bad
   moment: an ache of 0.3, halved when the player lines up the two rings of `Guide the set`. The cage carries the same two
   rings, lit on the limb, so the answer can be seen on the machine. A splint is taken from the rack, else a stolen medicine
   from the vaults; with neither the cage alone holds. The sap keeps her drowsy, never above 0.25.
3. **Cast.** The ribs of the cage close and the bone begins to knit at half speed. A Wright pours the resin (one geode,
   10 ml of ichor; unseen after a game hour): the cage fills with amber and, once it is hard, the bone knits at the full rate.
4. **Knit.** 0.133 a game hour, times the hive's economy rate (which has its learned hands in it), times 1 + 0.5 x the
   hive's medicine (rising while a healer is watched), times 1.3 with a splint in it, times up to 1.25 for a skilled healer.
   At 0.8 the bone holds. A mend half done goes with her (`med.inj`) and goes on from there.
5. **Mended.** The Cantor is asked to move her on to a niche.

Limbs only. A wound of the head or the trunk is not touched and not counted as this machine's: once her limbs are whole she
is sent to a cradle ("not the limbs").

**The healer** stands for at most 4 game hours of her own, or until her strain is 0.4, and tires only while there is work on the
board. While she works the hive learns medicine, 0.02 a game hour at a skill of 0.7 or more and in proportion below it; a
woman who knows nothing of healing teaches it nothing and has nothing copied, though her hands still ease the ache. She may
hide her craft (`hide`): the hive learns 0.7 less of it, and her patient mends just as fast. A woman with a hurt of her own
is sent to a bed. The panel counts what this arbour has copied from its healers (`Copied here from healers`).

The arbour asks for the injured itself, once a game hour: the captive with the most broken limbs, near or far, then, with a
patient on the board, the best rested healer from the niches.

**Far away.** Out of the world the same closed form runs on her record. A break that is over waits in `med.inj` at 0.8 and a
bound limb in `med.bound`, wherever she is taken, and an arbour that has her in the world puts them on her body. A woman who
is loaded anywhere else still shows the break until the framework reads `med.inj` itself.

## What the player can do

| | |
|---|---|
| guide the set | the two rings: a good match halves the ache. The answer says whether they met, came near, or were nowhere near |
| give the draught | a stolen medicine from the vaults eases her pain; not while she is out of her senses, for she would choke |
| warm the board, speak to her | small kindnesses |
| ease the cage | the pressure down to half; it only turns down |
| tap the ribs | hope, together, wait: a word she feels through the bone |
| take a splint, take clot-silk | from the rack, while there is any; a Drone brings more |
| loosen the bands, lift the fingers, open the cage | the release, in that order; the healer needs none of it |
| override | opens the arbour by force; the alarm knows |

## What the model shows

Half a ribcage bent over a board. One spine is rooted beside her head and arches over her to a hooked end; six deep ribs come
down from it on her left, webbed with chitin, turn in under the board and carry it; on her right there are only stumps, so
that a healer can stand there, on a low step grown out of the board's root. Her head lies in a net between two horns. The
machine stands one cell in front of its anchor.

* **The fingers** hang from the spine on tendons: folded with nothing to do, all at the limb while it is felt and set, one
  pad left on the cage while it knits. With a healer there two of them hang over her hands and copy them.
* **The cage** closes round the limb in `lim`, sized and turned by her own joint; `cg` closes it, amber fills it when the resin
  is hard, and `knit` lights the amber (and the beacon seen from far off). Between two limbs it goes up under the spine and
  comes down again. A forked bone carries a raised shin. Under a long skirt the cage does not go round the shin: it lies
  flat on the cloth, a saddle, with no prop and no white band.
* **The bands** go over the cage from hooks under the board's rim; loosened (`tie` 0) they hang from the hooks.
* **The healer's bar** lies under her palms; two cords go from it to the ends of the cage. With nobody there it lies on the rim.
* **The way out is seen step by step:** the bands hang, the fingers fold up, the cage opens as she is let go.
* **The rack** on the foot rib shows its true number of pieces: rolls of clot-silk on a peg, splints on the hook below. What the
  mending takes, a finger brings: it goes to the rack, carries the piece over her feet and lays it on the limb (at the arm on
  the healer's side it holds it out to the healer). What a hand takes slides off, what a Drone brings slides on.
* **The vein** along the spine follows the deck's power, and runs bright and quick while the resin goes from the gland on the
  foot rib to the cage. The Looks' `Resin glow` colours the vein,
  the amber and the seams of the chitin (these until the player gives the seams a colour of their own).

## What it never does

External splints and dressings only - nothing cuts, nothing is set into the body; limbs only, never the head or
the trunk; sedation never above 0.25; cage pressure capped; the healer's place can only heal.

## The row

| | |
|---|---|
| block | 581 `hdev_arbour` "Mending Arbour", carpet, light 5 |
| decks, halls | 2: `recovery` |
| tier | A |
| places | 2, pose `arbour`, `healer`; not counted as room for captives |
| release | "Open the cage" |
| power | 0.005 a place at work, let go last (care) when a deck runs short |
| teaches the hive | medicine (knowledge) up to 0.02 a game hour, by the skill of the healer at work |
| uses by the event | geodes 1 and ichor 10 a cast, clotsilk 1 a dressing, medicine 1 a break (a splint, when there is one); heat 0.01 a game hour |
| holds | a rack of medicine (splints) 2, clotsilk 4 |
| chores | `resin` (a Wright: 1 geode, 10 ichor), `carry` (a Drone: a roll of clot-silk, below 2), `splint` (a Drone: a medicine, at none) |

The row's `makes` and `eats` are 0.0: nothing here goes by the hour in the ledger.

The tile's state (`tile.st`), each key with the least change worth a push (0: any change):

| key | step | what it says |
|---|---|---|
| `lim` | 0 | the limb in the cage, 0..4 |
| `knit` | 0.05 | the knitting, 0..1 |
| `cg` | 0.25 | the cage closed, 0..1 |
| `fing` | 0.25 | the fingers at work, 0..1 |
| `clue` | 0 | where the two rings of the set belong |
| `tie` | 0 | the bands drawn (1) or hanging (0) |
| `silk` | 0 | the limb last bound in clot-silk, as `lim` |
| `roll`, `spl` | 0 | the rolls of clot-silk (0..4) and the splints (0..2) on the rack |

Its files: `sentient/hollow/kspec/arbour.py`, `sentient/hollow/dev_arbour.py`, `sentient/hollow/klines/arbour.py`,
`web/js/hollow/kind_arbour.js`, `web/js/hollow/pose_arbour.js`, `tests/kinds/arbour.py`. The design: plan.md WP-D2.5,
controls.md 4.2.7, client_arch.md 6.19, integration.md 2.1-2.3 (docs/factory-design/design/).
