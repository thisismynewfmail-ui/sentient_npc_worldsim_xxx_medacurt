# Fever Thorn (`thorn`)

Status: planned, wave D4 (WP-D4.3). Its row (`sentient/hollow/kspec/thorn.py`) is a stub with `live=False`: no hive
builds one, and its modules hold only the bones every kind starts from. The package that builds the kind replaces this
page with how it works.

The Hollow call it Iraeth-Nai, "the kindling tree".

## What it is

A tree of black chitin in a warm hall. A prick through the sleeve, a mild fever, and in five days her blood has learned
a town's sicknesses; the trunk presses out a serum that keeps the Hollow well above ground.

The Hollow are sterile and have no immunity; every Seeker, Reaper, Pilot and Mask that walks the surface brings its
sicknesses home, and the Masks' grown faces rot. The hive borrows human immunity. A trunk of black chitin twisted like a
spine lowers bone branches like a slow claw and taps amber-tipped glass thorns into her upper arms through the sleeve -
killed germs ground from the town-dust its units carry home; membrane leaves fan as a mild fever climbs, and the
root-veins pulse ember-orange with her warmth, heating the gallery. Over days her body raises antibodies; on her peak
day (the Cantor's schedule) she is brought back and the root-press in the trunk's glass bole draws her plasma through
coral fronds that turn from grey to gold as they load, and returns the rest. Eluted, it is serum: black vials a unit
takes before going out. Missions bring home town-dust, dust becomes doses, doses titre, titre serum, serum sends
missions out - a loop of days only the Cantor's planning keeps full.

## Where and how

* **Place:** deck 2 (the Sanguine Works): the Warm Gallery: a grove of trees in a warm, dim hall whose floor is veined
  ember-orange, the Root Hall at its far end.
* **Places and pose:** 1, reclined (in a chair grown from the trunk under the canopy; a line in the inner elbow on press
  days).
* **Tended by:** the Cantor (schedules doses, boosters and the press on the peak day), Seekers, Reapers, Pilots and
  Masks (bring town-dust, take doses), Wrights (refill the thorns, elute), Drones (vials).

## What it never does

A needle through the sleeve only; the fever mild and bounded (ceiling 38.5 C: above 38.0 the leaves fan cool air over
her - air, never water - and the gall's sap acts at 38.3); the induced fever runs only while she is in the Thorn's
session and ends on every way out (she cools to the hall's band within a game hour); no sweat and no damp tint is ever
drawn on her; one dose per 3 game days, at most three a course; any reaction stops it at once and bars her (no weals, no
mark); the press is draw-and-return (at most 1.5 plasma volumes a session) and never runs on the day of a frame or
Orrery draw.

## The row

| | |
|---|---|
| block | 499 `hdev_thorn` "Fever Thorn", chair, light 5 |
| decks, halls | 2: `warm_gallery` |
| tier | A |
| places | 1, pose `thorn` |
| release | "Unbind her" |
| power | 0.01 a place at work, let go third when a deck runs short |
| makes a game hour | serum 1, heat 0.05 |
| uses a game hour | towndust 0.25 |
| holds | adds room for serum 6; a tray of serum 12 |
| wanted most by | the harvest doctrine |

How the rates are read: the press: 3 doses times her titre in 3 hours; the fever's heat; town-dust a dose. Air alone
fans her.

The tile's state (`tile.st`), each key with the least change worth a push (0: any change):

| key | step | what it says |
|---|---|---|
| `tmp` | 0.05 | her fever, 0..1 = 37.0..38.5 C |
| `fan` | 0.25 | the leaves fanning, 0..1 |
| `dose` | 0 | doses (a counter) |
| `press` | 0 | the root-press at work |
| `fr` | 0.05 | the fronds loading, 0..1 |
| `vi` | 0 | vials in the rack, 0..6 |
| `bind` | 0 | the thorns bound |
| `gall` | 0.25 | the gall of ease, 0..1 |
| `clue` | 0 | the branch pins |

Its files: `sentient/hollow/kspec/thorn.py`, `sentient/hollow/dev_thorn.py`, `sentient/hollow/klines/thorn.py`,
`web/js/hollow/kind_thorn.js`, `web/js/hollow/pose_thorn.js`, `tests/kinds/thorn.py`. The design: plan.md WP-D4.3,
controls.md 4.2.3, client_arch.md 6.15, integration.md 2.1-2.3 (docs/factory-design/design/).
