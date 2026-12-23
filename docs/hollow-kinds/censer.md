# Lull Censer (`censer`)

*Vohra-Iru, "the slow breath".* A ribcage of bone grown shut round a flask of resin, swinging on a backbone from the vault over a
gallery of the ward. Twelve bone tines stand up out of its shoulders and tremble with the ward's unrest. When they have trembled hard
enough for long enough, its ribs draw in and it breathes: a pale haze sinks over everyone below, and what they were afraid of seems a
long way off. It holds nobody.

A fixture of the Fold (deck 1), tier A, block 488, no slots: one in a small hive, two in a medium one, one more for the harvest and the
transport doctrines. It hangs in the two galleries of the Shelf Ward and, small, on a short spine, in the deep pens (`hang` in the plan, `tile.g.h` in the
browser); its console stands on the floor at its anchor: a block the hive has
thrown a hide over and closed a cage of ribs on, a tilted slab on top with the lever, the port the resin goes in and the grate over the
throat. A spine leans out of its back and hooks the cord that runs from the lever up and along the vault to the root of the chain.

## What it does

| | |
|---|---|
| **Disquiet** (`dq`, the tines) | what the ward is worth, 20 s behind: the loudest four women of its hall and the mean of them all (fear, anxiety, anger; more for one who panics, fights or calls), one frantic woman by herself, a Shelf Ward's own `st.dq`, and up to 0.35 for the hive's alarm. Under the haze 65 % of it is taken off |
| **A breath** | 30 s with the disquiet at or over the threshold (0.6). 120 s long, a quarter of a resin. At most six in any game day, at least 60 s between two |
| **The haze** (`hz`) | full in about 20 s; gone in two or three minutes after the breath, in 20 s when it is purged: the vault draws it up. 10 m round the body, thinner over the last two, down to the gallery's floor; not into the machines of the next hall |
| **On a woman in it** | sedation of at most 0.35 - and never over 0.4 with everything else in her; her fear seen through a lens of 0.7; her stress 0.05 lower for a whole breath. All of it leaves as the haze does: her fear comes back, less what she has calmed of herself; one who was out of the world meanwhile gets hers back when she is in it again |
| **The reservoir** (`ch`) | 24 breaths (six resin). A Wright pours one resin, four breaths, when it is under a quarter |
| **For the hive** | 0.3 calm on its deck while it breathes, and nothing else; 0.005 power idle; shed second |

**It never breathes** - not by itself, and not at a Keeper's pull - and a breath under way ends at once, while anyone in its reach is
under consciousness 0.5, short of breath (SpO2 under 94), already sedated past 0.35 by something else, failing, or not an adult. The
Hollow do not feel it. The panel says who holds it back.

## Who works it

| Job | Caste | When | What it does |
|---|---|---|---|
| `refill` | Wright | the reservoir under 0.25 | pours one resin at the console's port: four breaths; seals a cracked glass |
| `restart` | Wright | it is stopped | draws the cap from the gills, lets the swing go |
| `breathe` | Keeper | disquiet 0.6 or more, and a pull would be obeyed (over the dial, resin, rested, nobody weak below) | pulls the cord: a breath now, inside every limit above; frees a braked swing |

Unseen (the player 80 m off) the same is done after 1 h, 3 h and half an hour, if the hive has the caste and the resin. A Wright's
service puts the dial back and lets a brake go.

## The panel

*Machine*: the crown of tines, the disquiet of the last minute, the loudest four women by name and what they are doing; the breath's
wave, the haze from the top tier to the floor and how it will clear, how many are in it; the charge, the day's breaths, when the next will
come; the swing, the throat (why it is not breathing), the whole organ from cord to ward. *Hive*: calm, resin, alarm. *Tamper*, *Looks*.

| Control | Class | When | What it does |
|---|---|---|---|
| Purge the haze | care | there is haze, or a breath | ends the breath; the vault draws the haze up and away: clean air in 20 s. They wake to it, afraid |
| Breath threshold (dial `thr`) | care | always | 0.6 up to 0.95: it breathes only above this, the Keeper's pull too. Fewer breaths, never more |
| Brake the swing | sabotage | swinging | it no longer breathes by itself, until a Keeper pulls the cord or a Wright serves it. It is heard |
| Slide the cap over the gills | sabotage | braked | stopped until a Wright uncaps it |
| Crack the reservoir | sabotage | charged, not breathing | the glass splits, its level sinks to nothing, the ember goes out; and up to six resin of the hive's store sour. Loud |
| Take the resin canister | loot | 16 breaths in the glass | 4 hush resin: the sixteen breaths they are |
| The governor (`ov_open`, `ov_push`) | sabotage | | breaks it, as on every machine of the factory |

The sequence `capseq` (cap the censer) is the brake, then the cap. No lock. Nothing a player can do starts a breath, thickens the haze or
lowers the threshold.

**Looks**: the haze's tint (violet at the hive's setting), the ember's strength, and the colour of its light (the ember, its veins and the
root's lights). Presets: Hive, Smoke, Amber.

## What to look for

* A breath begins: the lever dips, the cord runs down with it and shivers, the ribs draw in for two seconds, and the haze comes out of the
  gills - a crowd of it, then puff after puff until the breath is over. None is born after; what hangs there thins, or, purged, climbs.
* The pendulum hangs still: braked, capped, stopped, or dark.
* Tines standing quiet: the ward is quiet, or already lulled. A blur: a breath is coming.
* The ember behind the gills: its charge; dark, it is dry or cracked. The level in the glass belt: how many breaths are left.
* The gills shut by black plates: capped. The coal's glow then stands round the spine's root in the vault
  while the hive has power. A dark crack across the glass, and the level sinking.
* An alarm frightens the ward, and the ward's fright calls the haze: come loudly and you will find them drowsy.

## For the code

* Server: `sentient/hollow/dev_censer.py` (row `kspec/censer.py`, words `klines/censer.py`, checks `tests/kinds/censer.py`). Between two
  calls the process runs from event to event in closed form (`_advance`): one step of a day lands where 1200 of a second do.
* `st`: `dq`, `hz`, `ch` 0..1, `cap`, `crack`, and `br` - the breaths so far, plus a half while the brake holds the swing.
* Fx: `hollow_haze {pos, on}` at a breath's start and end; its exhalation is the effect's own sound (30 m). Its voice (18 m): the spine
  creaking at each end of the swing, the tines rattling with the ward.
* Lines: the panel's answers, the log and the first sight of it (`sight.censer`). What the women say of the haze is the ambient word `haze` (`captive_lines`): the Censer puts its
  hall into the deck's ambience while the haze lies there.
* Client: `kind_censer.js`. The console, cord and root are a geometry variant by `g.h`; the pens' small body (`g.h` under 4.5 up) is the
  same one at 0.54 on a shorter spine. Everything of chitin that moves (carapace,
  shutters, crack, lever, cord) is one draw with a bone each. Without power or switched off nothing moves and the lights are at a quarter;
  the haze thins away between 34 and 46 m, before the far shape takes over. Items: `hush_resin`.
* Boundaries: it touches nobody; its one effect is bounded, reversible and barred from anyone weak; minors are never in it.
