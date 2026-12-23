# Grading Carousel (`carousel`)

Status: built (WP-D3.1). The wheel is one number, its phase; every reading, every push and every exit is worked out from it.

The Hollow call it Ithaerek-Varr, "the turning that weighs".

## What it is

A wheel of six ribbed cradle-plates turning in heavy swings past six stations: weight, blood, breath, nerve, bone, band.
What it learns of a woman decides which hall she goes to.

The factory's sorting brain, made visible. Every newcomer - and every captive again after three game days in rotation
(two in archive hives) - stands on one of six cradle-plates near the rim of a black disc six metres across. A mast of
vertebrae goes up through its middle and never turns; six long bone arms hang folded from the mast's crown, and each
unfolds only over a plate with a woman on it: up over her head, down outside her, and then in to her hand or her face,
and back the same way before the disc moves. A rail of bone runs from plate to plate. The disc turns sixty degrees at a time, 6 swings a game hour (times the
Lung's rhythm and the deck's power): six swings are one grading.

| station | what happens | what the hive reads |
|---|---|---|
| plate | the treadle under her soles goes down two centimetres | build |
| lancets | five drops climb five glass threads | blood type, haemoglobin, platelets, titre, marrow |
| horn and grip | one long breath, one squeeze of a bulb | stamina, voice |
| bell | a clapper behind her says when it likes | nerve |
| pane | lines of light on glass beside her | mind; the anatomy study |
| bander | a soft bracelet over her sleeve, a small light on it | her place in the Tally |

A reading is as sure as the dial and the dwell that took it. Where it is too unsure the Cantor takes the middle of all
women instead. Out of the world her own record is opened once, when the grading ends; until it has been, her entry is
marked unsure and nothing is guessed. What it learns is her ledger entry; the Cantor sends her on by it, through one of six gates.

## The chain behind it

Climbers on the Endless Stair turn the line shaft; the shaft turns the disc. Under a torque of 0.3 the disc moves at a
third of the pace, and only with a Keeper leaning on the long lever at its edge (chore `turn`); in the player's sight with no Keeper
there it stands. The finished bands stand on a horn at the bed's near edge, as many as the tray holds. Each woman read leaves a ledger entry, a grade and a band; a newcomer leaves town dust as well, a new
subject a reflex (only if the bell rang for her) and a line of anatomy (only if the pane was lit).

## What she can do

Falter: shallow breath, a slack grip, a stare at the wrong lamp. Stamina, voice and nerve then read low, times
(1 - 0.35 falter), and she goes somewhere gentler. A reading that disagrees with the last sure one is noted in her entry.
While the floor spares her she rides on and no arm comes to her.
A woman who faints on the plate, or whose breath runs short, is asked nothing more on that visit, whatever she does after.
Women on neighbouring plates whisper it to each other over the rail. Her other modes: endure, watch, plead, panic.

## What a player can do

* **Halt** it: it stops at the next station until a Keeper restarts it. **Mute** the bell: no fright, no nerve reading,
  no reflex, until a Wright finds the wrap.
* **Four dials**, each only downward: lancets 5 to 1, horn and grip 1 to 0.4, bell 1 to 0.2. Less asked, less learned.
* **Let her down:** lock the ratchet, wait while the wheel swings to rest, open her cuffs, lower her plate. Or hold
  "Trip her cuffs".
* **Cloud** her entry: the hive no longer trusts what it knew of her. **Jam** the empty wheel: nobody in the hive is
  graded until a Wright has cleared it. **Take a band:** a spare, four a game day.

Clues: a ring of amber round the ratchet is the lock; an ember under a raised pawl, with every arm stuck half out, a
jam; arms folded tight mean it is switched off, arms hanging slack that it has no power; the bell's clapper hangs wrapped when it is muted; the
seam under the rim is the deck's power; a slow, even swing means somebody is pushing.

## Where and how

* **Place:** deck 1 (the Fold): the Intake Hub, a domed round hall at the end of the Intake Lane with six out-gates in
  its wall (the Tally Spindle's count-room opens off it).
* **Places and pose:** 6, standing (back to a ribbed cradle-plate on the turning wheel, wrists in loose bracelets at her
  sides, feet on the weighing plate; positions turn with the wheel's angle).
* **Tended by:** Keepers (load at the hub, receive at the out-gates), Wrights (lancets, bells, re-tests), the Cantor
  (reads the ledger).

## What it never does

Fingertip drops only, no lasting mark; the startle is a sound, never a blow, a touch or a jet at the face; the anatomy
schematic is drawn on a pane beside her and shows bones, vessels, heart and lungs only - never her surface or outline;
the breath horn stops at SpO2 94; nothing touches the torso; the band is a removable bracelet over the sleeve, and it
replaces the Maw's burned mark in every hive (never a burn; an old mark fades within 3 game days of release).

## The row

| | |
|---|---|
| block | 563 `hdev_carousel` "Grading Carousel", cube, light 6 |
| decks, halls | 1: `hub` |
| tier | A |
| places | 6, pose `carousel`; not counted as room for captives |
| release | "Lower her plate" |
| power | 0.01 a place at work, let go second when a deck runs short |
| makes a game hour | ledger 1, grade 1, census 1 |
| makes once from each new woman | towndust 0.2, reflex 0.04 (bell heard), anatomy 0.06 (pane lit) |
| uses a game hour | torque 0.3 |
| holds | a tray of census 12 |
| wanted most by | the transport doctrine |

How the rates are read: a woman graded: an entry in the ledger, a grade, a band. She leaves for a gate once the entry of
this visit is written (`ledger.fin`); an older entry is only why she came. Under torque 0.3 a Keeper turns it at a third of the pace.

The tile's state (`tile.st`), each key with the least change worth a push (0: any change):

| key | step | what it says |
|---|---|---|
| `k` | 0 | the wheel's step, 0..5 |
| `tq` | 0.1 | torque, 0..1 |
| `act` | 0 | the stations at work (6 bits) |
| `mute` | 0 | the bell muted |
| `pane` | 0 | the lantern pane lit |
| `jam` | 0 | the ratchet jammed |
| `lock` | 0 | the ratchet locked |
| `cuf` | 0 | the plates whose cuffs hang open (6 bits) |
| `ban` | 0 | the women whose bracelet has its light (6 bits) |
| `mag` | 0 | whole bands on the bander's stack, 0..12 |

Its files: `sentient/hollow/kspec/carousel.py`, `sentient/hollow/dev_carousel.py`, `sentient/hollow/klines/carousel.py`,
`web/js/hollow/kind_carousel.js`, `web/js/hollow/pose_carousel.js`, `tests/kinds/carousel.py`. The design: plan.md
WP-D3.1, controls.md 4.1.1, client_arch.md 6.1, integration.md 2.1-2.3 (docs/factory-design/design/).
