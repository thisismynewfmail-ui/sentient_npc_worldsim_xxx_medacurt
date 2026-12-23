# Consoler (`consoler`)

Status: planned, wave D5 (WP-D5.2). Its row (`sentient/hollow/kspec/consoler.py`) is a stub with `live=False`: no hive
builds one, and its modules hold only the bones every kind starts from. The package that builds the kind replaces this
page with how it works.

The Hollow call it Nyrehhl-Nai, "the soft one".

## What it is

A faceless figure of warm, clouded resin on a bench grown from the wall. It lays its hand over hers and hums in a voice
she knows, taken by the Echo Cistern: the hive has measured that fear spoils its work.

The hive measured that fear spoils its products - cloudy gems, broken chords, stuttering pacers, a fluttering heart,
escapes - and that a frightened woman calms beside someone who holds her hand and hums. It grew the someone: a faceless
effigy of warm, cloudy resin, amber light moving inside it like blood, sits on a bench grown from the wall; its
over-long jointed fingers rest over her hand while its throat-reeds hum in the kept voice of someone she loves, taken by
the Echo Cistern. Comfort she knows is false - the most haunting coping in the hive: rigid at first, then sagging, at
last leaning on it, or turned away to the end. The Cantor seats donors, pacers and the Heart's next woman here before
their turn.

## Where and how

* **Place:** deck 1 (the Fold): alcoves (2x2) at the Shelf Ward gallery heads and off the Intake Hub, one beside the
  Choir Lung's ring.
* **It may also grow** in an empty alcove of the lower decks (`ring_alcove_*`, `root_alcove_*`) when the hive gives
  itself a new machine.
* **Places and pose:** 1, seated (on the bench, a soft cuff at the left wrist; otherwise free to turn away).
* **Tended by:** Keepers (bring the frantic; seat donors and pacers before their turn), the Cantor (orders it).

## What it never does

It never grips; only her hand is touched; nothing is done to her body; she may pull away (its hand lifts and waits);
hush fades after release; the player speaks only from a fixed list, never free text.

## The row

| | |
|---|---|
| block | 492 `hdev_consoler` "Consoler", stool, light 5 |
| decks, halls | 1, 2: `hub`, `landing_d1`, `spoke1_w`, `intake`, `recovery` |
| tier | C |
| places | 1, pose `consoler`; not counted as room for captives |
| release | "Open the cuff" |
| power | 0.005 a place at work, let go first when a deck runs short |
| makes a game hour | calm 0.05 |
| uses a game hour | voices 0; heat 0.005 |
| holds | a tray of voices 1 |
| wanted most by | the choir doctrine |

How the rates are read: a voice the Echo Cistern keeps is read, never used up.

The tile's state (`tile.st`), each key with the least change worth a push (0: any change):

| key | step | what it says |
|---|---|---|
| `hum` | 0.1 | the hum, 0..1 |
| `vc` | 0 | 0 its own voice, 1 a kept one |
| `hand` | 0 | 0 lifted, 1 resting |
| `ph` | 0 | phrases said through it (a counter) |

Its files: `sentient/hollow/kspec/consoler.py`, `sentient/hollow/dev_consoler.py`, `sentient/hollow/klines/consoler.py`,
`web/js/hollow/kind_consoler.js`, `web/js/hollow/pose_consoler.js`, `tests/kinds/consoler.py`. The design: plan.md
WP-D5.2, controls.md 4.1.8, client_arch.md 6.8, integration.md 2.1-2.3 (docs/factory-design/design/).
