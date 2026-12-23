# Drover's Ring (`drover`)

Status: planned, wave D3 (WP-D3.6). Its row (`sentient/hollow/kspec/drover.py`) is a stub with `live=False`: no hive
builds one, and its modules hold only the bones every kind starts from. The package that builds the kind replaces this
page with how it works.

The Hollow call it Zhouveth-Kael, "the round".

## What it is

Six chitin arms swing from a bone hub at the foot of the only shaft of daylight in the hive; a soft cord runs from each
to a wrist. Bodies kept still too long are walked here until their strength comes back.

A horse-walker for people. A great bone hub like a shoulder socket hangs at the light-shaft's foot and swings six long
ribbed chitin arms like a spider's legs, each trailing a soft cord to a woman's wrist, round a worn track under the only
sky in the hive; the weakest walk at a supported arm, forearms on a padded bar, her steps guided. Stock kept still for
days - in cocoons, cradles, frames, niches - loses tone, and tone is what the labour halls run on (the wheel, the stair,
the oars, the beam). It is also where the herd talks, looks up at the light, trades plans - and sits down on the track
together to stop the round.

## Where and how

* **Place:** deck 1 (the Fold): the Paddock, a round hall under the courtyard with a grated 2x2 light-shaft to the
  surface (the factory's only daylight; a window onto it from the Intake Hub).
* **Places and pose:** 6, walking (a circle 4 m round, a soft cuff over the sleeve on a 1.5 m cord; the weak with
  forearms on a padded bar).
* **Tended by:** Keepers (rounds), Wrights (the clutch), the Carillon (calls the hushed to it).

## What it never does

No harness on the body, only a padded forearm bar for the weak; the clutch slips at any pull over 15 kg (nobody
dragged); never faster than 1.1 m/s and paced to her energy; the boom stops for anyone who stumbles; the cuff is over
the sleeve.

## The row

| | |
|---|---|
| block | 491 `hdev_drover` "Drover's Ring", cube, light 4 |
| decks, halls | 1: `paddock` |
| tier | B |
| places | 6, pose `drover`; not counted as room for captives |
| release | "Open her cuff" |
| power | 0.002 a place at work, let go second when a deck runs short |
| makes a game hour | nothing |
| uses a game hour | torque 0.3 |

How the rates are read: the boom; her tone is her body's own, no resource of the hive.

The tile's state (`tile.st`), each key with the least change worth a push (0: any change):

| key | step | what it says |
|---|---|---|
| `a` | 0.01 | the boom's angle at the push (rad) |
| `w` | 0.01 | its speed (rad/s) |
| `sup` | 0 | arms supported (6 bits) |
| `sat` | 0 | eased down (6 bits) |
| `jam` | 0 | the hub jammed |
| `slip` | 0 | the clutch slipping (a counter) |

Its files: `sentient/hollow/kspec/drover.py`, `sentient/hollow/dev_drover.py`, `sentient/hollow/klines/drover.py`,
`web/js/hollow/kind_drover.js`, `web/js/hollow/pose_drover.js`, `tests/kinds/drover.py`. The design: plan.md WP-D3.6,
controls.md 4.1.7, client_arch.md 6.7, integration.md 2.1-2.3 (docs/factory-design/design/).
