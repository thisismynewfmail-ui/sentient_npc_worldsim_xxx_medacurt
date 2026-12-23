# Grading Carousel (`carousel`)

Status: planned, wave D3 (WP-D3.1). Its row (`sentient/hollow/kspec/carousel.py`) is a stub with `live=False`: no hive
builds one, and its modules hold only the bones every kind starts from. The package that builds the kind replaces this
page with how it works.

The Hollow call it Ithaerek-Varr, "the turning that weighs".

## What it is

A wheel of six ribbed cradle-plates turning in heavy swings past six stations: weight, blood, breath, nerve, bone, band.
What it learns of a woman decides which hall she goes to.

The factory's sorting brain, made visible. Every newcomer - and every captive again after three game days in rotation
(two in archive hives) - stands on one of six cradle-plates round the rim of a wheel 5 m across that turns in heavy
ratchet swings past six stations whose bone arms unfold from the dome: the plate (height and weight: build); the lancet
hollows (a drop from each fingertip climbs a glass thread: blood type, haemoglobin, platelets, titre, marrow readiness);
the breath horn and grip bulb (stamina, voice); the startle bell (a sharp sound behind her and how fast she settles:
nerve - and every new subject teaches the Reapers how people flinch); the lantern pane (a schematic of her bones and
heartbeat drawn on glass beside her: the anatomy study); the bander (a chitin bracelet over her sleeve, twin to a vial
on the Tally Spindle). What it learns is the ledger the Cantor allocates by; the wheel then delivers her to the out-gate
of the work she fits, doing a Keeper's sorting walk itself. Her resistance bites: a weak grip or a short breath,
whispered from cradle to cradle, lowers her grade, and the hive learns to re-test the suspected.

## Where and how

* **Place:** deck 1 (the Fold): the Intake Hub, a domed round hall at the end of the Intake Lane with six out-gates in
  its wall (the Tally Spindle's count-room opens off it).
* **Places and pose:** 6, standing (back to a ribbed cradle-plate on the turning wheel, wrists in loose cuffs at her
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
| block | 485 `hdev_carousel` "Grading Carousel", cube, light 6 |
| decks, halls | 1: `hub` |
| tier | A |
| places | 6, pose `carousel`; not counted as room for captives |
| release | "Lower her plate" |
| power | 0.01 a place at work, let go second when a deck runs short |
| makes a game hour | ledger 1, grade 1, census 1, towndust 0.2, reflex 0.04, anatomy 0.06 |
| uses a game hour | torque 0.3 |
| holds | a tray of census 12 |
| wanted most by | the transport doctrine |

How the rates are read: a woman graded: an entry in the ledger, a grade, a band; town-dust a newcomer, reflex and
anatomy a new subject. Under torque 0.3 a Keeper turns it at a third of the pace.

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

Its files: `sentient/hollow/kspec/carousel.py`, `sentient/hollow/dev_carousel.py`, `sentient/hollow/klines/carousel.py`,
`web/js/hollow/kind_carousel.js`, `web/js/hollow/pose_carousel.js`, `tests/kinds/carousel.py`. The design: plan.md
WP-D3.1, controls.md 4.1.1, client_arch.md 6.1, integration.md 2.1-2.3 (docs/factory-design/design/).
