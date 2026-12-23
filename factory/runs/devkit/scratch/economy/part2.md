
### 2.4 From the row to flows

| field | what the engine does with it |
|---|---|
| `draw`, `idle` (pu) | its deck must supply `draw` x working women + `idle` (care kinds: x everybody in it); stopped: `idle`; off in SHED or on a dark deck: nothing (economy.py:1590-1602) |
| `needs_power` | False: no band touches it, nobody is let go for want of power |
| `shed` 1..5, None | SHED idles what has `eff_shed` <= 2 (own `shed`, + 1 where the hive's doctrine wants the kind, 602); RELEASE lets go by the own `shed`, lowest first, never 5 or None |
| `makes`: a line | made by the settle: row x working units x `rate()`. rhythm, flow, temper, nerve: 2.2's formulas instead. power: `power_of` 1370 |
| `makes`: a stock, a knowledge | **nothing happens by itself**: your `work()` calls `ECO.made` and `LG.put` or `ECO.learn`. The first key is the main product; `_how` marks one that comes by event |
| `eats`: a stock, water | taken from the bank every beat: row x working units x hours, **not** x the multiplier. Short: everybody gets the same share, in `dev["sat"][res]`. `care=True`: for all occupants, in full, what is missing becomes a debt |
| `eats`: torque rhythm flow temper nerve calm heat | a threshold, nothing is used up: sat 1 at or above the number, else 0 |
| `eats`: sap pneuma charge brine light, a knowledge | **taken by nobody, checked by nobody**: read `ECO.level`, pay with `ECO.draw_line` |
| `stores` | raises the cap for each standing device (lumen: cells, water: units) |
| `heat` | warmth it asks of its deck. Only `COMFORT_KINDS` (shelfward orchard somnarium consoler lavage cradle vigil, 116) are kept warm by floor lamps below .7 |
| `mult` | rhythm .85+.25R, perfusion .85+.3P, anatomy 1+.1, hands 1+.3, upgrade 1+.1 a level (only if named), calm .8+.2C, heat .6+.4H; product x .5 with a fault, then held to .6..1.4 = `dev["mx"]` |
| `tray` | `{res: whole units}`: `LG.put` fills it to there, the belts empty it |

Working units (`workers` 695): women not failing, each x (.7 + .3 tone) if `tone` is named (loom .8 + .2) x (.85 + .15 nerve) if `grip` is named or it is crowned; a fixture without places counts 1 while it runs, day and night.
`rate()` 1160 = worst `sat` x power factor x `mx`. **`made(res, h)` = row x units x rate x h.**

**One game hour of the demo** (deck 2, two women with tone .8, all lines fed; `run_demo.py flows`): torque .578, rhythm .699, heat .984. `mx` = (.85 + .25 x .699) x (.6 + .4 x .984) = 1.018. Units 2 x .94 = 1.88. Power FULL, every sat 1, so `rate` = 1.018.
Out: silk .5 x 1.88 x 1.018 = **.957**, pneuma .0574, heat .0383 pu. In: salt .1 x 1.88 = **.188** and water .376 (without the multiplier). Power .01 x 2 + .004 = .024 pu, half a lumen cell. Each woman: strain +.02, less .0083 of drift.
At bank .45 (DIM) rate is x .75; with a fault `mx` falls to .6; if the salt lasts half the beat, `sat.salt` is .5 and so is all output.

### 2.5 The 33 rows: what the engine does, what is yours

Measured with every place full, everything it eats in plenty, `mx` 1.1 (`v_rows33r.py`). **Bold: the row's number is not what its page means**; the right-hand side says how to put it right. "0.0 + needs" = write 0.0 in the row and let a chore's `needs` or `ECO.draw` pay at the event.

| kind (places) | the engine takes, makes a game hour | yours |
|---|---|---|
| carousel (6) | torque threshold | at a grading's end: `LG.put` towndust, `learn` reflex and anatomy, the census, ledger and grade records |
| tally (0) | - | census records; look at `hive["eco"]["freeze"].get("census")` first |
| shelfward (10) | - | springs in `st.w`; `draw_line("sap", .002)` a grille lift |
| censer (0) | **resin .25**, calm .3, day and night | a charge is four breaths: 0.0 + needs (`refill`); no calm while it does not breathe (`eco_units`) |
| carillon, lavage (4), drover (6) | torque threshold (not the carillon) | carillon: sap .002 a grille it opens |
| consoler (1), mimic (1) | calm .05; - | mimic: `learn("mimic", ECO.made(...))` |
| lexicon (1) | - | `learn("lexicon", x, town)`; the hoard goes through `LG.hoard_route`, 10 things a gh |
| ignition (4) | charge .55 | each woman x how calm she is: `eco_units` |
| lung (6) | water .3, pneuma .252 | rhythm is the engine's |
| orrery (1), bellows (1) | salt .01; water .04 | haem, ichor: `LG.put` goes straight to the bank; bellows also lumen |
| spinneret (1) | ichor 13.3 = 20 a bobbin: right | clotsilk |
| thorn (1) | **towndust .25 = 6 a day; heat .055 always** | a pinch a dose: 0.0 + needs; heat only in the fever (`eco_units` 0 otherwise); serum 3 doses x titre |
| bloom (1) | **ichor 60 a gh = 1440 a day** | 60 a cycle: 0.0 + `ECO.draw` when a cycle starts |
| orchard (6) | gel, salt .03, water .6; **haem 6 a gh** | 1 a transfusion: 0.0 + `ECO.draw(..., care=True)` |
| arbour (2) | **geodes 2, clotsilk 2, ichor 20, medicine 2 a gh; what is missing becomes a debt** | a fracture, a dressing, a cast, an injury: all 0.0 + `needs`; `learn("medicine", x)` |
| inmost (1), ganglion (1) | flow and temper; nerve | inmost: lumen; ganglion: `ah.ns` = her noise 0..1 |
| lattice (6), mirrorhands (1) | - | `learn("reckon", x)`; `learn("hands", x, skill)` |
| murmur (1) | calm .4 on its own deck | `eco_reach` names the decks its veins reach |
| galvanic (8) | **salt .16, water .8**, heat .44, power .66 | salt .02 and water .1 are a running STRING's: `eco_units` 1 for both; the string's own power curve in `eco_power`; a restart `draw_line("charge", .2)` |
| stepmill (6), galley (8) | torque .931, heat .248; sap .455, heat .331 | - |
| yoke (2) | **water 17.6, heat .176** | 8 and .08 are a BEAM's with both ends worked: `eco_units` 1 a full beam, else 0 |
| palate (1) | food 4 (while she sits: right), water .05 | gel to the bank, salt to the tray, `learn("gel_q", x)`, `learn("home", x, town)` |
| somnarium (4) | - | the shift clock (2.8) |
| mindseye (1) | **tools 1 a gh = 24 a day** | a tool a design: 0.0 + needs; designs |
| throatway (1) | **plates .025 a gh** | a plate every 40 trips: 0.0 + `ECO.draw`; a trip `draw_line("pneuma", .02)`, a dock `draw_line("sap", .001)` |
| vigil (1) | water .005 | light in its own `st`, lumen to the tray |

Proof of the difference over a day (`v_event_price.py`): an Arbour with two women who only rest eats 20 geodes, 6 rolls of clot-silk and 300 ml of ichor and leaves debts of 28 geodes and 42 rolls; with 0.0 in the row it eats nothing.

### 2.6 Hooks and functions

| hook on your class | returns | note |
|---|---|---|
| `eco_units(hive, dev, res, occ)` | working units for `res` (each make, each eat, the `heat` it asks), None = the engine's count | **replaces** it: give 0 yourself when stopped or she fails; `occ` = `[{slot, nid, med, ah, world, failing}]`, `ah` None out of the world; no `now`; an exception is swallowed |
| `eco_power(hive, dev, occ)` | pu made now | nothing is applied to it: no `sat`, no `mx`, no stop (1370) |
| `eco_reach(hive, dev)` | decks 1..3 a calm maker serves | else its own |
| `eco_puts = True` | only vine and cradle | your `work()` puts what `_adapt` (2759) puts until then |
| `session_s(H, hive, dev, slot, med)` | clock s, None = no end | converts a `cap_vol`; default from the row (devices.py:590) |
| `exit_t(H, hive, dev, slot, n, sm)` | clock time a goal is reached | goal sessions, section 02 |
| `session_done(H, hive, dev, slot, nid, n, sm, now)` | - | once a session; `n` None out of the world |

`dev["pend"] = {res: units a gh}` replaces a row's `eats` for one device until you remove it (0 stops the taking).

| function | gives |
|---|---|
| `ECO.running(dev)` | not broken, stopped or jammed (`dev.on`, `st.on`, `dev.jam`, `st.jam`) |
| `ECO.made(H, hive, dev, res, h, occ=BG.occ_of(H, dev))` | what it makes in `h` GAME HOURS; pass `occ`, else it is read again |
| `ECO.rate`, `band`, `power_factor` `(hive, dev)`; `ECO.level(hive, line, dev)` | as the last settle left them |
| `LG.put(hive, res, x, dev)` | tray or bank, returns what went in; the rest is spilled and counted |
| `ECO.draw(hive, res, x, care=False, now=None)` | what was got: nothing under the reserve or while a debt stands; `care=True` always gives, and books the debt |
| `ECO.draw_line(hive, line, x)` | sap pneuma charge brine: what the line had |
| `ECO.stock_of, cap_of, reserve_of (hive, res)`, `ECO.view(hive)` | the ledger; all a panel shows |
| `ECO.tagged(hive, "line:torque", now)`, `ECO.fallbacks(hive)`, `ECO.locked_out(hive, dev, now)` | 2.8, 2.9 |

`ECO.put(hive, line, x)` with torque, calm, heat, rhythm, power or light banks nonsense under `eco["stock"]` (`v_puts.py`): lines are never put, only sap, pneuma, charge and brine may be.

### 2.7 The closed form: how to write `bg`

A hive nobody watches must live the same life: one step of a day must give what 1200 steps of a second give.
1. **Hours really worked** = `effort(hive, dev) * dtc / GH`. The settle ran before you: `sat` is the share of this whole beat that was fed, so scale by it. `if rate > 0` counts a beat that starved after a quarter as a full one (trap 4).
2. **Constant rate**: `min(cap, v + rate * h)`. **Towards a value**: `goal + (v - goal) * exp(-h / T)`. No loop over seconds, no rounding: at 1 s a rate of .02 adds .0004, and `round(v, 4)` loses the rest.
3. **Cut at every limit inside the step**: the supply (`min(made, left * N)`), the goal, her session's end. The framework stops `bg` at `taken.end_t` (`_session_bg`, devices.py), not your `work()`: weigh her hours there yourself.
4. **Whole things are events**: add to an accumulator in `dev["proc"]`, put `int(acc)`, keep the rest.
5. **`bg` touches `sm["med"]` only.** No record is read or written before her session's end (U9); `catch_up` carries the mirror onto her record when she comes into the world.
6. **The drift**: with `med_drift = False` the beat mends every held woman at the outside rates (plasma -.25, strain -.2, hoarse -.2, hush -.15, bone +.05 a day; `beat2.py:121`); your `in` comes on top. With `True` you must do it all yourself.

### 2.8 Power

| band of its deck | bank | your kind | care kinds (`care=True`, shed 5) |
|---|---|---|---|
| FULL | from .6 | factor 1 | fed first, factor 1 |
| DIM | .3 to .6 | bank/.6 | 1 |
| SHED | .15 to .3, back to DIM at .32 | `eff_shed` <= 2: 0; others bank/.6 | 1 |
| RELEASE | .05 to .15 | as SHED, and each clock second one device lets its women go (own shed 1..4) | 1 |
| FAILED | under .05 | 0; every powered holder lets go | from the cells while they last |

- **You need no code for the bands**: `effort()` goes to 0, so nothing is made and nothing is done to her; she keeps her seat in DIM and SHED. The engine opens the holds in RELEASE and FAILED (`release_one` 2092); your release hook must never refuse. Show the idle machine (`st.run`, a loose rope), never a tighter one.
- The bank moves by (given - needed + a third of the surplus)/6 a gh. Shortfalls are met from the lumen cells down to the **care reserve** = 6 gh x worst care load/.05 cells (`care_reserve` 1302). A dark deck lights again when its bank reaches .1, 1 gh after deck 3 stands lit, or by a black start (charge 1.0, bank .2). With the cells dry, women leave the care and comfort kinds of a dark deck after .25 gh.
- **Shift clock**: A 00-08, B 08-16, C 16-24 (`alloc.SHIFT_H`); hour = (t/50 + 6) % 24. `session.kind = "shift"` is staffed by rosters, 8 gh. `shift_cut` stands until a restart at that Somnarium: `ECO.resume(dev, by, hive=hive)`, with `hive`.

**Fallbacks** (`_fallbacks` 3495; a flag with the tag behind it): water under .25 `water`; a cold ward `lamps` (the engine burns cells); a dark deck `blackstart`; torque under .3 `wheel` and `trays`; pneuma under .3 `walk`; sap under .25 `crank`. On every branch only `blackstart` (the `spark` chore) and `walk` (Drones carry crates) have anyone who acts; hidden trays empty by themselves after 2 gh (loom 3), watched ones by the `collect` chore. `water`, `wheel` and `crank` are only shown.

### 2.9 Sabotage, tags, repair, loot

`apply_effect` (panel.py:3688) calls `ECO.sabotage`; your `do_<verb>` runs before it and must not call it. No effect touches a body; the alarm is the panel's (one door, `raise_alarm`), a flash or a sound yours.

| effect | does | ends |
|---|---|---|
| `stop` | `st.on` False, `proc.stopped` | `restart` (chore), `ECO.resume(dev, by, hive=hive)` |
| `jam` | the same + `dev.jam` (and `st.jam` if the row has it) | `unjam` |
| `break` | `broken`; refused while someone is in it | regrowth (2.13; trap 5) |
| `line_zero:<line>:0` | emptied once (sap, flow to .2, rhythm to .3, water never under its reserve) | production |
| `line_zero:<line>:<h>` | held there for h; the machine runs on | h, or `ECO.mend` at a service |
| `line_zero:<line>@dev:<h>`, `@deck` | only this device's share (one deck's) is missing; h 0 = until mended | the same |
| `line_zero:mainspring...` | `st.w` 0 | the same |
| `nerve_zero:<deck or @deck>:<h>` | nerve 0 there | h, or a restart at that Ganglion |
| `stock_spoil:<res>:<all, tray, flask, session, n>` | goods lost (`all` = this device's `stores`) | production |
| `stale:<ledger lexicon designs hands home reel alloc reading voice face>` | knowledge a little worse | relearning (`alloc`: never, trap 5) |
| `lockout:<h>`, `freeze:census:<h>`, `false_sum` | flags in `eco` | h; the next mission. Nobody reads the first two yet: ask `ECO.locked_out` or `eco["freeze"]` in your code |
| `shift_cut` | rosters stand | restart there |

- **Tags** (`ECO.tag` 3370): the deck, every line and stock the row *makes*, and all three decks + `line:power` if it makes power. They stay while the effect stands and .5 gh longer (a spoilt or looted stock up to 24 gh). While a tag stands the shortage is the player's work: no gate is relaxed, no woman added (`care_critical` 3536).
- **Who repairs**: Wrights through `chores.py`; `hive_hand` (devices.py:734) refuses the player, None and strangers.
- **Loot** (`take_loot` 3850): `take:tray` whole units, `take:hoard`, `take:<item>:<n>`; never under the care reserve ("reserve"), else "empty"; items in `LOOT` (economy.py:158). The panel does it all: you write only the row's effect.
- **Trays**: belts at torque .3 run (.4 + torque) x (.9 + .1 rhythm) blocks a second to the deck's gullet; deck 1's gullet is home; decks 2, 3 by capsule at pneuma .3 (.004 a crate of 6), else by hand (2, 3 gh a round). Goods on their way count in the needs, are not in the bank.
