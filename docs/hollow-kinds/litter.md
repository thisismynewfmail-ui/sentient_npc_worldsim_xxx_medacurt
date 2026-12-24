# Litter (`litter`)

Status: planned, wave D7 (package d7-litter). Its row (`sentient/hollow/kspec/litter.py`) is a stub with `live=False`:
no hive builds one, and its modules hold only the bones every kind starts from. The package that builds the kind
replaces this page with how it works.

The Hollow call it Kheirael-Nai, "the carried, standing".

## What it is

A low step under a hatch, and the frame that stops there: open ribs of bone, a footboard, a back brace, a padded bar. A
woman who is moved between two halls stands in it, awake, her hands where others have worn the ribs smooth, and is
carried at walking pace over the heads of the rest to the next step.

Every eighth hanger of the Fold's, the wards', the ring's and the Recovery Wing's ways may be a litter. When the hive
moves a woman between two halls that both have a litter step, and the way runs, she rides instead of being walked: she
steps up, the bar is laid across, and the way takes her over the factory, with all of it below her. She calls to the
ones she knows. She looks for a way out, and for you.

## Where and how

* **Place:** a litter step at a hatch of the Fold's, the wards', the ring's and the Recovery Wing's ways: a low
  footboard in the floor under the hatch's side.
* **Places and pose:** 1, standing (upright on the footboard, her back to the brace, the padded bar across her waist
  outside her clothes, both hands free to hold the side ribs).
* **Tended by:** a Keeper at each step (she helps her up and down), Wrights (a stopped way with somebody on it is their
  first job).

## What it never does

She stands, awake, dressed as she came, and nothing holds her but a padded bar across the waist outside her clothes.
Adults only, by the rule of every door of the Hollow (`hollow.takeable`, asked again at every step up), and only one who
can stand the ride: who is unconscious, injured, sedated or bleeding goes by the soft car. One to a hanger; never lying,
never slung or hooked, never head down. Never faster than 1.2 m/s, never through rock without its lamp and never more
than 20 s of it. A way that stands lowers her at once, so nobody is left hanging, and a visitor can lower her at any
time.

## The row

| | |
|---|---|
| block | 1001 `hdev_litter` "Litter", carpet, light 5 |
| decks, halls | 1, 2, 3: `vault_hall`, `flight_works`, `intake`, `hub`, `shelf_n`, `shelf_s`, `throat_d2`, `recovery`, `throat_d3`, `yard` |
| tier | B |
| places | 1, pose `litter`; not counted as room for captives |
| release | "Lower the litter" |
| session | `transit` |
| power | 0.001 idle, let go last (care) when a deck runs short; it works without |
| makes a game hour | nothing |
| uses a game hour | nothing |

How the rates are read: its own lamp; the way carries it.

The tile's state (`tile.st`), each key with the least change worth a push (0: any change):

| key | step | what it says |
|---|---|---|
| `dock` | 0 | the step: 0 empty, 1 a litter stands at it, 2 she is on her way |
| `bar` | 0 | the padded bar across |
| `low` | 0.1 | how far it is lowered on its line, 0..1 |
| `lamp` | 0.25 | its own lamp, 0..1 |

Its files: `sentient/hollow/kspec/litter.py`, `sentient/hollow/dev_litter.py`, `sentient/hollow/klines/litter.py`,
`web/js/hollow/kind_litter.js`, `web/js/hollow/pose_litter.js`, `tests/kinds/litter.py`. The design: the transport of
the factory (transport.md), sections 7 and 9.
