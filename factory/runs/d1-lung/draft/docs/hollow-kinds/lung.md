# Choir Lung (`lung`)

The Hollow call it Azuul-Ohm, "the lung of the choir". Block 496 `hdev_lung`, tier A, six places, release "Open her cuffs".
Deck 1, the landing round the Vital Column (`landing_d1`).

## What it is

Two great lungs hang in a cage of black ribs at the head of the hive's column, lit from inside. Six pacers recline in a
ring of thrones round its foot, each with a mask on a ribbed hose. A factory's pumps, belts and glands must move in one
rhythm or they fight, and the Hollow found no steadier clock than calm human breath. So the lung listens to theirs and
breathes with it, and the hive keeps time by the lung.

**It follows her. Nothing in it sets, slows or paces her breath** (audit F5): there is no verb that does, its dial slows only
the factory's clock, and the module writes nothing to her body (its own checks hold that).

## How it works

1. **Her breath is her own.** `breaths()` reads it from her fear and her effort: 11 a minute at rest, up to 27.
2. **The lung's breath is two of theirs.** Its period (`per`, 6 to 14 s) settles on twice the ring's mean breath in 20 s.
3. **Their calm is the hive's rhythm.** `rhythm = mean(0.4 + 0.6 nerve x (1 - fear)) x min(1, pacers / 4) x synchrony`, floor
   0.3, followed over 60 s. Synchrony is `1 - 0.6 x strikers / pacers`.
4. **Their breath is the hive's pneuma**, the pressure the Throatways run on: 0.042 a masked pacer a game hour, by the
   ledger. Each hose valve that is shut keeps a third of it back.
5. **The mask lifts by itself** at fear 0.59, nausea 0.39 or a blood oxygen of 94.5, a hair before the row's stops (0.6, 0.4, 94), and
   is laid on again when she is calmer, no sooner than 20 s later. A session lasts at most 8 game hours.

### The breath strike

A pacer may refuse the rhythm: her will flag `strike`, out of anger, courage and her ties to a neighbour who has just refused.
One alone is a dent in the synchrony. **Two inside 30 s are one stutter of the whole hive**: rhythm falls to its floor for a
minute, every machine that runs on it takes a jolt of wear (a worn one may fault), the effect `hollow_strike` goes out, and the
machine's log names the one who began. The ones who stood together keep a tie, and each remembers that it can be done.

Seen from outside, nothing of this is scripted: fear lifts a mask, a lifted mask costs pneuma and rhythm, less rhythm slows
the machines, and a frightened ring near a stutter is likelier to refuse again.

### Away from the player

Out of the world the same sums run in closed form, cut where a session or a stutter ends, so one long step and many short ones
give the same numbers. Her share of a strike is then 0.05.

## The panel

| control | class | what it does |
|---|---|---|
| ease | care | the factory's clock down to 0.6: less rhythm handed on, the lung's breath longer by 1.3; hers as it was |
| unmask | care | lifts one woman's mask; it stays off until a Wright comes |
| decouple | sabotage | first step of stilling the lung: every mask lifts |
| valve 1, 2, 3 | sabotage | the hose valves in turn; with the third the lung is still, pneuma at 0 and rhythm at its floor for two hours |
| free | release | opens her cuffs |

A Wright's chore `restart` (4 s at the first pipe's valve; 3 game hours if nobody is there to see) opens the valves, lays the
masks on and starts it again. No control starts or adds to any strain on her.

## What you see

| part | what it shows |
|---|---|
| the lungs' rise and fall | `ph`, `per`, longer while `ease`; sunk, dark and clear enough to see their airways when `still` |
| their light | `rh`; it falters for two seconds at a stutter |
| a bulge in the arms and the windpipe | the breath going in |
| a bulge down the three pipes | `pn`, pneuma on its way |
| the bone wheels on the pipes | open, or hauled shut (`still`) |
| a mask on her face or on its hook | `mask`, a bit a throne |
| a shudder | `stut` has gone up |

`rh` low, no two of its breaths are quite as long. Her chest moves at her own breath (`hx.bp`), or against the ring at her own
pace while she strikes.

One lung has three lobes, the other two and a notch, as lungs do. The spine stands off the middle; one rib is splinted, one
short. The model has two lays, for the small hive's hall and for the larger ones (`PLAN`, chosen by the tile's `g.R`). The
thrones are grown over the hive's own socket blocks; the seat is 0.64 m high and 0.19 m nearer the axis than the cell's middle.
**`SEAT_H` and `SEAT_IN` stand in both `dev_lung.py` and `kind_lung.js`** and `tests/kinds/lung.py` compares them for every
hall size.

## The tile's state

| key | step | what it says |
|---|---|---|
| `ph` | 0.05 | the breath's phase at the push |
| `per` | 0.5 | its period, 6..14 s |
| `rh` | 0.05 | the rhythm, 0..1 |
| `pn` | 0.05 | pneuma, 0..1 |
| `mask` | 0 | masks worn (6 bits) |
| `still` | 0 | stilled |
| `ease` | 0 | the factory's clock slowed |
| `stut` | 0 | stutters (a counter) |

Uses a game hour: water 0.05 a pacer; power 0.004 a place at work and 0.004 idle, let go fourth when a deck runs short.
Wanted most by the transport and choir doctrines.

## Its files

`sentient/hollow/kspec/lung.py` (the row), `sentient/hollow/dev_lung.py`, `sentient/hollow/klines/lung.py`,
`web/js/hollow/kind_lung.js`, `web/js/hollow/pose_lung.js`, `tests/kinds/lung.py`. The design: plan.md WP-D1.2, controls.md
4.1.12, client_arch.md 6.12, integration.md 2.1-2.3 (docs/factory-design/design/).
