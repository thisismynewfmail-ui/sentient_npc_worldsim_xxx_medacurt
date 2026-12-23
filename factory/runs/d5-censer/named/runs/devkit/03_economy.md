# 03 The hive's body: economy, logistics, the Cantor, chores, growth, far hives

For these fields of `kspec/<key>.py`: `draw idle needs_power shed makes eats stores heat mult tray`, `session entry exit fit med stops recovery`, `chores`, `doctrine`; and for `work`, `tick`, `bg`, `session_done` and the `eco_*` hooks in `dev_<key>.py`.
Read on `factory-next` dd46038 (11:46 UTC; to carry the line numbers to a later tip: `python3 DK/scratch/economy/renumber.py <old> <new>`). Every number was read (`file:line`) or run (the demo, or `DK/scratch/economy/v_*.py`); what I could not check says "(unverified)".
`F` = `/tmp/claude-0/s/700943689241/scratchpad/factory`, `DK` = `$F/runs/devkit`, `W` = your worktree. Bare `.py` names lie in `sentient/hollow/`. `ECO` = economy, `LG` = logistics, `BG` = background, `CANTOR` = cantor.
1 game hour (gh) = 50 clock s, 1 game day = 1200 clock s, day 0 begins at 06:00. A rate without a unit is per game hour.

**Nothing of this runs in the game yet.** `manager._hive_beat` still runs the v1 beat for every hive; WP-30 will send `gen == 2` hives to `beat2.run`. Until then a kind's economy lives only in the stand-in hive of `tests/hollowstand.py`. In a gen-1 hive `ECO.is_v2` is False and `made`, `put`, `draw`, `learn` give 0.

**Three rules carry most of this section:**
1. **The settle reads a number in `eats` or `makes` as "per working woman and game hour".** Many rows mean something else by it ("a cycle", "a transfusion", "a beam": *How the rates are read* in `docs/hollow-kinds/<key>.md`). Then write 0.0 in the row and pay at the event. Table 2.5 says which rows.
2. **Lines are the engine's, stocks are yours.** The settle makes torque, calm, heat, sap, pneuma, charge, water and power from the row; your `work()` puts the stocks and teaches the knowledge. A line you put yourself counts twice.
3. **One function changes her body**, over the hours really worked; `tick` and `bg` both call it.

**The ten-minute path**: (1) read your row, its page and your line in 2.5; (2) copy the shape of `DK/demo/economy/dev_demo.py` into your stub; (3) fill what all 33 stubs leave empty: `session entry exit fit med stops recovery chores verbs effects`; (4) copy `kinds_demo.py` to `tests/kinds/<key>.py`; (5) run section 3; (6) go through the checklist.

## 1. The skeleton (proven)

    cd $W && PYTHONDONTWRITEBYTECODE=1 python3 -B $DK/demo/economy/run_demo.py             # everything, 8 s of CPU: ALL OK
    ... run_demo.py runner      # one section: flows bg equal watched starve power sabotage loot chores cantor twin own runner

It reads the preview; `HOLLOW_TREE=$W` reads your tree. What the preview lacks (`chores.py`) it loads out of `fp/wp23` in memory.

`demo` is the Reed Bench: two women wind reed cord on a slow spool, the belts carry the cord away, the spool's fan breathes a little into the air ducts, and every forty cords a Wright fits new reeds. The economic half of its row (the whole file: `dev_demo.py`, 147 lines):
```python
draw=0.01, idle=0.004, needs_power=True, shed=2,          # pu a woman, pu while it stands; shed 2: off in SHED
makes={"silk": 0.5, "pneuma": 0.03, "heat": 0.02},        # the FIRST key is the main product (the allocator's)
eats={"salt": 0.1, "water": 0.2, "torque": 0.3},          # a stock, the cisterns, a line read as a threshold
stores={"silk": 10.0}, heat=0.005,                        # +10 to the silk cap a device; pu of warmth it wants
mult=("rhythm", "tone", "heat"), tray={"silk": 4},
st={"tray": 0, "run": 0.1, "reed": 0.25},                 # what the tile shows, and the step worth telling
session={"kind": "session", "cap_h": 30.0, "min_h": 2.0}, entry=[["med.strain", "<", 0.25]],
exit=[([["med.strain", ">=", 0.55]], ("cradle", "berth"), "tired")], stops=[[["med.strain", ">=", 0.6]]],
fit={"apt": (("med.grade.stamina", 1.0), ("calm", 0.2)), "hist": ("tired",)}, med={"strain": {"in": 0.02, "cap": 0.6}},
chores=[{"job": "restart", "caste": ("wright",), "when": [["dev.proc.stopped", "is", True], ["dev.jam", "is", False]], "w": 1.25, "dur": 4.0, "fn": "restart", "unseen_h": 3.0},
        {"job": "unjam", "caste": ("wright",), "when": [["dev.jam", "is", True]], "w": 1.6, "dur": 5.0, "fn": "unjam", "unseen_h": 2.0},
        {"job": "string", "caste": ("wright",), "when": [["dev.st.reed", "<=", 0.25]], "w": 0.9, "dur": 6.0, "needs": {"resin": 1}, "fn": "string", "unseen_h": 2.0}],
verbs={"free": "release", "halt": "sabotage", "wedge": "sabotage", "pinch": "sabotage", "take_cord": "loot"},
effects={"halt": "stop", "wedge": "jam", "pinch": "line_zero:pneuma@dev:4", "take_cord": "take:tray"}, doctrine={"wants": {"labor": 1.3}, "gate": None},
```
The class. `reeds(dev)` reads the exact supply (0..1) from `dev["proc"]`:
```python
def effort(hive, dev):                             # the share of this turn really worked, 0..1 - never `if rate > 0`
    if not ECO.running(dev) or reeds(dev) <= 0.0:
        return 0.0
    return min(1.0, ECO.rate(hive, dev) / max(0.6, f_(dev.get("mx"), 1.0)))
def at_stop(med):                                  # the row's `stops`: from here on she only sits
    return f_(med.get("strain")) >= STRAIN["cap"]
def on_her(med, h):                                # THE rule on her body over h worked game hours; never rounded
    if not at_stop(med):
        med["strain"] = min(STRAIN["cap"], f_(med.get("strain")) + STRAIN["in"] * h)

@register                                          # (devices.register, dev_basic.from_spec: the row must exist)
@from_spec
class Demo(Kind):
    kind = "demo"
    def st0(self, dev):
        return {"tray": 0, "run": 0.0, "reed": 1.0}                  # exactly the row's st keys, every supply full
    def tick(self, H, hive, dev, slot, n, ah, dtc, now):             # her, in the world
        on_her(med_of(n), effort(hive, dev) * dtc / GH)
        return []
    def bg(self, H, hive, dev, slot, nid, sm, dtc, now):             # her, out of it: the index mirror only
        on_her(sm_med(sm), effort(hive, dev) * dtc / GH)
    def session_done(self, H, hive, dev, slot, nid, n, sm, now):     # once, at her session's end (n None out of the world)
        CANTOR.note(hive, nid, "best", kind=self.kind, now=now)
    def eco_units(self, hive, dev, res, occ):                        # who works for `res`: a make, an eat, the heat it asks
        if reeds(dev) <= 0.0 or ECO.level(hive, "torque", dev) < ROW["eats"]["torque"]:
            return 0.0                                               # it stands: nothing made, no salt and no water taken
        on = [o for o in occ if not at_stop(o["med"])]               # (the settle does not read `stops`)
        if len(on) == len(occ):
            return None                                              # the engine's own count: tone, grip, nobody who fails
        return ECO.workers(None, hive, dev, ECO.row(self.kind), res, {dev["id"]: on})       # ... of those who still work
    def work(self, H, hive, dev, dtc, now):                          # the device, once a turn, whoever sits there
        st, pr, q = dev.setdefault("st", {}), dev.setdefault("proc", {}), 0.0
        if ECO.is_v2(hive):
            left = reeds(dev)                                        # the turn is cut where the supply gives out
            q = min(ECO.made(H, hive, dev, "silk", dtc / GH, occ=BG.occ_of(H, dev)), left * REED_N)
            if q > 0:
                LG.put(hive, "silk", q, dev)                         # into the tray; a full tray spills
                pr["reed"] = max(0.0, left - q / REED_N)
        st["tray"] = int(f_((dev.get("tray") or {}).get("silk")))
        st["reed"] = round(reeds(dev) * 4.0) / 4.0
        st["run"] = round(effort(hive, dev), 2) if q > 0 else 0.0
        return shown(dev, ROW["st"])                                 # True: tell the browsers
    def string(self, H, hive, dev, by=None):                         # the chore's fn: chores.do saw to `by` and the resin
        dev.setdefault("proc", {})["reed"] = 1.0; dev.setdefault("st", {})["reed"] = 1.0
        return True
```
(`f_`, `med_of`, `sm_med`, `shown` come from `dev_cradle.py:61-266`.) `restart` and `unjam` need their row and no code; `repair`, `regrow`, `service` and `collect` not even a row (2.12).

**What the run proves** (dd46038):

| section | result |
|---|---|
| `runner` | `test_hollow_kind.py` U1 U2 U3 U5 U8 U9 U-E U-C: 79 ok, 0 failed (1 skip: the layout places no `demo`) |
| `own` | `kinds_demo.py`: rates, DIM, short torque, the last reeds, the chore, the halted twin: 10 ok |
| `equal`, a day at 1 s / 20 s / 120 s beats | fed: silk +23.109 / 23.110 / 23.115, strain .3496 / .3500 / .3500; salt runs out: silk +33.76 / 33.87 / 33.88 |
| `watched`, 6 gh | two women in the world or out of it: silk 5.671 both, strain .1397 / .1379 |
| `starve` | no salt: no cord, the women stay seated, strain falls .0900 to .0733; both Stairs stopped: torque .078, the bench stands and eats nothing, back within 2 gh; one of the two at her stop: half the cord, half the salt |
| `power` | bank .80 full rate 1.018; .45 DIM .764; .22 SHED 0 (in a labour hive .373: the doctrine wants it); .10 RELEASE and .02 FAILED: both women out within 10 clock s |
| `sabotage`, `loot` | tags, refusals (player, None, stranger), restart, unjam, pinch and its mend; care reserve: 1 cell "reserve", 5 cells gives 3 |
| `chores` | the castes' own check `kind_chores("demo")`: 52 checks, 0 failed; without a Wright still halted after 4.8 gh, with one restarted unseen |
| `cantor` | two rested women seated within 4.4 gh, the strained one is not; at strain .58 she is in the cradle 1.2 gh later |
| `twin` | the bench halted: 0 of the hive's women worse off in any field |

## 2. Reference

### 2.1 Who calls what, when

`beat2.run` (`beat2.py:54`): (1) `BG.ready`: turns due are worked, moves due land; (2) `ECO.settle` in closed form over the beat, then the dark decks' moves; (3) reach, the alarm's decay; (4) the device cursor: your `work`, then your `bg` for each woman out of the world; (5) `growth.step`, `cantor.advance`, the unseen hand, moves, `cantor.decide`; (6) sounds, social life, the gallery, the drift of the held.

| cadence (`background.py:101-117`) | when | a beat | the Cantor decides every |
|---|---|---|---|
| near | the player within the hive's bounds + 60 blocks | 1 clock s | 30 clock s |
| far | within 1000 blocks | 20 | 40 |
| remote | beyond | 120 | 120 |

- **`work(H, hive, dev, dtc, now)`** gets the clock s since this device's last turn (`v_dtc.py`): **near 1 to 20**, for each beat works only a twentieth of the devices (`cursor` 260); far 20; remote 3 turns of 40, or one of 120 with nobody out of the world in it; up to 1200 in a one-day step. Power makers and makers of cells take a turn every 20 s, at most 12 a beat (`turn_steps` 513). So nothing the player must see at once can wait for `work()`: a verb or `tick` shows it.
- **`tick`** runs only for women in the world, **`bg`** only for women out of it. Both get the END of their step as `now`; `H.now()` inside a kind is wrong in a long step.
- Logistics is not part of `beat2.run`: `H.logi.beat` every 1 (watched) or 10 clock s, `after_beat` after each beat (`logistics.py:1303, 1330`). A harness that forgets them sees every tray fill and spill.
- The first settle spills what lies over the caps: a bare hive starts with haem 8 of cap 6 and ichor 400 of 300.

### 2.2 The lines (`ECO.level(hive, line, dev)`, 0..1)

*At once* = recomputed each beat from who works now, smoothed with the time constant; *stored* = a tank, made minus used. Rates are the rows'. `m` is `rate()` (2.4).

| line | kind | made by | falls by | read by | when it is short |
|---|---|---|---|---|---|
| torque | at once, 30 clock s | stepmill .15 a climber x m | to its target | belts run at .3 and faster above; threshold .3 of carousel, lavage, drover, ignition | belts stand, trays wait, those four stop |
| rhythm | at once, 60 | lung: mean(.4 + .6 x her nerve grade) x min(1, pacers/4) x (1 - .6 x share on strike), never under .3 | | factor .85 + .25R of 14 kinds, belt speed, wear | everything a little slower, wears faster |
| flow | at once, 30 | inmost: .4 + .6 x calm of its deck; .25 for 60 clock s after a handover; empty .1 | | heat reaches the decks x min(1, flow/.6) | the halls cool |
| temper | at once, 120 | inmost: .2 + .4 x alarm | | castes | |
| nerve, per deck | at once, 20 | ganglion: mean(1 - `ah.ns`) of its women; nobody in it .5; none built 1.0 | | grip .85 + .15N of crowned work | crowned work weaker |
| calm, per deck | at once, 60 | murmur .4 a woman, censer .3, consoler .05; `eco_reach` names the decks | | factor .8 + .2C, flow, minds | |
| heat, per deck | at once, 120 | dynamo .04, galvanic .05, stepmill .04, galley .04, yoke .08, thorn .05; x flow; shared by need | | factor .6 + .4H; comfort kinds | under .7 the wards' floor lamps burn cells |
| sap | stored | galley .055 a rower | .025 + .0004 a held woman + .02 at alarm .4 | doors, grilles, `draw_line` | grilles by hand |
| pneuma | stored | lung .042 a woman | .02 | capsules .02 a trip, goods .004 a crate | under .3 crates walk |
| charge | stored | ignition .125 a woman | .02 | launch .6, black start 1.0 | |
| brine | stored | a Wright's `brine` chore (salt 1, water 2) | .02 | trunk .92 + .06 x brine | |
| water | cisterns, 40 units + 20 a yoke | yoke 8 | drinking .03 a held, .01 a loose woman, then the kinds in `WATER_ORDER` (vine first to stop, orchard last; a kind not in the list never stops first) | `sat.water` | the last 15 % is for drinking only; dry: a debt |
| power | a bank per deck | dynamo .35 a walker, galvanic | 2.8 | everything powered | 2.8 |
| light, mainspring | not in the ledger | vigil, shelfward: your own `st` | | | |

- Founding values (`LINE0`, economy.py:145): torque .5, sap .7, water .6, pneuma .6, rhythm .6, flow .7, temper .3, charge .5, brine .6, heat .8, nerve 1, calm .3. **With no producer built a line stays there**: no leak, no need, no fallback. The same happens when its only producer is *broken* (trap 5).
- `rhythm`, `flow`, `temper`, `nerve` follow the formulas above; the number in the row is ignored.

### 2.3 Stocks, counters, knowledge (`ECO.stock_of`, `cap_of`; economy.py:147-152)

"Wanted until" is the target the need vector fills towards (`_targets` 2899); need = (T - stock - .8 x goods on their way) / T, 0 from 90 % of the cap, 1.0 while a debt stands.

| stock (unit) | cap + a device | start | made by | goes to | wanted until |
|---|---|---|---|---|---|
| haem (flasks) | 6 + orrery 6 | 8 | orrery .58 | perfusion .25 a day for each woman in a kind with `perfusion` and each vine; a transfusion | .5 a perfused place + 4 |
| clotsilk | 6 + spinneret 8 | 6 | spinneret .667 | repairs, dressings | 2 a fault + 3 a wreck + 4 |
| ichor (ml) | 300 + bellows 300 | 400 | bellows 35 | rest 10, spinneret 20 a bobbin, bloom, casts | 100 + 60 a bloom + 20 a spinneret |
| serum (vials) | 6 + thorn 6 | 6 | thorn 1 | the units, by mission | 4 |
| towndust | 12 | 2 | carousel .2, missions | thorn, a dose | 1 |
| bloom | 2 + bloom 3 | 1 | bloom 1 a cycle | growth 3, regrowth 1 | 3 a queued device + wrecks |
| salt | 10 + palate 6 | 6 | palate .03 | orrery, orchard, galvanic, brine | 48 gh of use + 4 |
| resin | 6 + censer 6 | 4 | cradle .02 | censer (1 = four breaths) | 48 gh of use + 2 |
| gel (a flask is .2) | 10 + vine 4, palate 10 | 8 | vine .35, palate .16 | feeding .025 a held woman; orchard | 24 gh of use |
| food, tools, medicine | 60, 99, 99 | 6, 0, 0 | raids, the Lexicon's sorting; medicine also arbour | palate 4; mindseye 1 a design; arbour 1 an injury | - |
| plates, silk | 99 | 10, 8 | loom .5, .3 | repairs, growth, crowns | 6 + faults + 6 queued; 2 + 3 a missing crown |
| gems, geodes | 99 | 4, 2 | frame 1; cocoon | repairs, growth; fractures | 4; 2 |
| designs | 3 + mindseye 3 | 0 | mindseye .15 | growth | 1 while something is queued |
| crowns | 99 | 8 | a Wright's `crown` chore | crowned places | places + 2 |
| lumen (cell = .05 pu-gh) | 40 + galvanic 20 | - | loom, bellows, inmost, vigil, frame; charged by a string | the battery of every deck | 24 |

- **Counters** live on the hive, not in `eco`: `faces`, `reach` (0..1), `money`; `hoard` is things by identity (`LG.hoard_add`, `hoard_route`).
- **Knowledge** (`ECO.study(hive, key, sub)`, `ECO.learn(hive, key, x, sub=None)`, 0..1; run in `v_know.py`): `reflex anatomy mimic reckon gel_q designs_p` and medicine as a skill: `learn(hive, key, x)`. **`lexicon`, `home`, `hands` are kept per town or skill: without `sub` nothing is learnt and 0.0 comes back.** `seen ledger grade census known known_places lures voices` are records on the hive (`hive["census"]`, `["ledger"]`, `["known"]`, ...): `learn` and `put` do nothing with them, your code writes them.
- Readers today: anatomy (factor 1 + .1), hands.crafting (loom) and hands.medicine (cradle, arbour; 1 + .3), reckon (missions). The rest raises needs only; nobody reads it yet (grep on every branch).
- **Fluids** (`haem ichor gel`, `LG.FLUIDS` logistics.py:122) go by vein: `LG.put` banks them at once and never fills a tray. The rows of orrery, bellows, orchard and palate still name one in `tray` (and carousel, tally, consoler, mimic, mirrorhands a knowledge): that number does nothing.
- **Care reserve** (`ECO.reserve_of`, economy.py:996): what a non-care draw or loot can never take: lumen 6 gh of the worst care load, gel, salt, haem 6 gh of the care kinds' use, water 15 % of the cisterns, anything else 0.

### 2.4 From the row to flows

| field | what the engine does with it |
|---|---|
| `draw`, `idle` (pu) | its deck must supply `draw` x working women + `idle` (care kinds: x everybody in it); stopped: `idle`; off in SHED or on a dark deck: nothing (economy.py:1617-1629) |
| `needs_power` | False: no band touches it, nobody is let go for want of power |
| `shed` 1..5, None | SHED idles what has `eff_shed` <= 2 (own `shed`, + 1 where the hive's doctrine wants the kind, 629); RELEASE lets go by the own `shed`, lowest first, never 5 or None |
| `makes`: a line | made by the settle: row x working units x `rate()`. rhythm, flow, temper, nerve: 2.2's formulas instead. power: `power_of` 1397 |
| `makes`: a stock, a knowledge | **nothing happens by itself**: your `work()` calls `ECO.made` and `LG.put` or `ECO.learn`. The first key is the main product; `_how` marks one that comes by event |
| `eats`: a stock, water | taken from the bank every beat: row x working units x hours, **not** x the multiplier. Short: everybody gets the same share, in `dev["sat"][res]`. `care=True`: for all occupants, in full, what is missing becomes a debt |
| `eats`: torque rhythm flow temper nerve calm heat | a threshold, nothing is used up: sat 1 at or above the number, else 0 |
| `eats`: sap pneuma charge brine light, a knowledge | **taken by nobody, checked by nobody**: read `ECO.level`, pay with `ECO.draw_line` |
| `stores` | raises the cap for each standing device (lumen: cells, water: units) |
| `heat` | warmth it asks of its deck. Only `COMFORT_KINDS` (shelfward orchard somnarium consoler lavage cradle vigil, 122) are kept warm by floor lamps below .7 |
| `mult` | rhythm .85+.25R, perfusion .85+.3P, anatomy 1+.1, hands 1+.3, upgrade 1+.1 a level (only if named), calm .8+.2C, heat .6+.4H; product x .5 with a fault, then held to .6..1.4 = `dev["mx"]` |
| `tray` | `{res: whole units}`: `LG.put` fills it to there, the belts empty it |

Working units (`workers` 722): women not failing (**one at her `stops` counts on**: take her out in `eco_units`), each x (.7 + .3 tone) if `tone` is named (loom .8 + .2) x (.85 + .15 nerve) if `grip` is named or it is crowned; a fixture without places counts 1 while it runs, day and night.
`rate()` 1187 = worst `sat` x power factor x `mx`. **`made(res, h)` = row x units x rate x h.**

**One game hour of the demo** (deck 2, two women with tone .8, all lines fed; `run_demo.py flows`): torque .578, rhythm .699, heat .984. `mx` = (.85 + .25 x .699) x (.6 + .4 x .984) = 1.018. Units 2 x .94 = 1.88. Power FULL, every sat 1, so `rate` = 1.018.
Out: silk .5 x 1.88 x 1.018 = **.957**, pneuma .0574, heat .0383 pu. In: salt .1 x 1.88 = **.188** and water .376 (without the multiplier). Power .01 x 2 + .004 = .024 pu, half a lumen cell. Each woman: strain +.02, less .0083 of drift.
At bank .45 (DIM) rate is x .75; with a fault `mx` falls to .6; if the salt lasts half the beat, `sat.salt` is .5 and so is all output.

### 2.5 The 33 rows: what the engine does, what is yours

Measured with every place full, everything it eats in plenty, `mx` 1.1 (`v_rows33r.py`). **Bold: the row's number is not what its page means**; the right-hand side says how to put it right.

- **"0.0 + needs"** = write 0.0 in the row and pay at the event, by a chore's `needs` or by `ECO.draw`. The same for a *product* that comes at times (a pressed dose, a finished design): 0.0 in `makes`, and `LG.put` your own constant x `ECO.rate(hive, dev)` when it is done (`ECO.made` gives 0 then). Only the settle and `ECO.made` read the numbers; Cantor, growth, E10 and the validator read the keys (`v_zero_rows.py`).
- **A number that is not 0.0 must be a steady flow, best ONE PLACE's share**: `U-E` asks row x places. A beam is `4.0` with `eco_units` 0 unless both work, else None. A whole machine's rate (`8.0`, `eco_units` exactly 1 while it runs) flows as well, but today's runner reads it 2 to 9 % short (`v_places.py`, `v_whole_rate.py`) and asks an *eat* of it x places all the same; both reported: do not bend a sound row for these two. A *line* cannot be 0.0, the settle multiplies it: one that comes at times (the Censer's calm) is red in U-E whatever you write. Reported.
- **U-E's women have fear .25 and no grades.** If your yield hangs on either, say so in `tests/kinds/<key>.py`: `def woman(bed, her, t): her.pin(fear=0.0); her.med["grade"] = {g: 1.0 for g in KS.GRADES}` and `REACH = {"woman": woman}` (`REACH["bed"]`: what stands round it). That alone turned ignition's charge and galvanic's power green (`CALM=1 v_ue_kinds.py <key>`).
- Red in U-E on the drafts of 12:00 UTC: mindseye (designs, tools), bloom (bloom) and orrery (haem, .58 an hour only while she is drawn, 2.9 once a day): 0.0 and the event; inmost (lumen); galvanic (power: her fear; heat, salt, water: the runner's); yoke: the runner's; ganglion (nerve: trap 18); censer.

| kind (places) | the engine takes, makes a game hour | yours |
|---|---|---|
| carousel (6) | torque threshold | at a grading's end: `LG.put` towndust, `learn` reflex and anatomy, the census, ledger and grade records |
| tally (0) | - | census records; look at `hive["eco"]["freeze"].get("census")` first |
| shelfward (10) | - | springs in `st.w`; `draw_line("sap", .002)` a grille lift |
| censer (0) | **resin .25**, calm .3, day and night | a charge is four breaths: 0.0 + needs (`refill`); calm only while its breath lies there (`eco_units`) |
| carillon, lavage (4), drover (6) | torque threshold (not the carillon) | carillon: sap .002 a grille it opens |
| consoler (1), mimic (1) | calm .05; - | mimic: `learn("mimic", ECO.made(...))` |
| lexicon (1) | - | `learn("lexicon", x, town)`; the hoard goes through `LG.hoard_route`, 10 things a gh |
| ignition (4) | charge .55 | each woman x how calm she is: `eco_units` |
| lung (6) | water .3, pneuma .252 | rhythm is the engine's |
| orrery (1), bellows (1) | salt .01; water .04 | haem, ichor: `LG.put` goes straight to the bank; bellows also lumen |
| spinneret (1) | ichor 13.3 = 20 a bobbin: right | clotsilk |
| thorn (1) | **towndust .25 = 6 a day; heat .055 always** | a pinch a dose: 0.0 + needs; heat only in the fever (`eco_units` 0 otherwise); serum at the press, 3 doses x titre: 0.0, put it yourself |
| bloom (1) | **ichor 60 a gh = 1440 a day** | 60 a cycle: 0.0 + `ECO.draw` when a cycle starts |
| orchard (6) | gel, salt .03, water .6; **haem 6 a gh** | 1 a transfusion: 0.0 + `ECO.draw(..., care=True)` |
| arbour (2) | **geodes 2, clotsilk 2, ichor 20, medicine 2 a gh; what is missing becomes a debt** | a fracture, a dressing, a cast, an injury: all 0.0 + `needs`; `learn("medicine", x)` |
| inmost (1), ganglion (1) | flow and temper; nerve | inmost: lumen; ganglion: `ah.ns` = her noise 0..1 |
| lattice (6), mirrorhands (1) | - | `learn("reckon", x)`; `learn("hands", x, skill)` |
| murmur (1) | calm .4 on its own deck | `eco_reach` names the decks its veins reach |
| galvanic (8) | **salt .16, water .8**, heat .44, power .66 | salt .02 and water .1 are a running STRING's: .0025 and .0125 a place, `eco_units` 0 while the ring is open; the string's own power curve in `eco_power`; a restart `draw_line("charge", .2)` |
| stepmill (6), galley (8) | torque .931, heat .248; sap .455, heat .331 | - |
| yoke (2) | **water 17.6, heat .176** | 8 and .08 are a BEAM's with both ends worked: 4.0 and .04 a place, `eco_units` 0 unless both work |
| palate (1) | food 4 (while she sits: right), water .05 | gel to the bank, salt to the tray, `learn("gel_q", x)`, `learn("home", x, town)` |
| somnarium (4) | - | the shift clock (2.8) |
| mindseye (1) | **tools 1 a gh = 24 a day** | a tool a design: 0.0 + needs; designs |
| throatway (1) | **plates .025 a gh** | a plate every 40 trips: 0.0 + `ECO.draw`; a trip `draw_line("pneuma", .02)`, a dock `draw_line("sap", .001)` |
| vigil (1) | water .005 | light in its own `st`, lumen to the tray |

Proof of the difference over a day (`v_event_price.py`): an Arbour with two women who only rest eats 20 geodes, 6 rolls of clot-silk and 300 ml of ichor and leaves debts of 28 geodes and 42 rolls; with 0.0 in the row it eats nothing.

### 2.6 Hooks and functions

| hook on your class | returns | note |
|---|---|---|
| `eco_units(hive, dev, res, occ)` | working units for `res` (each make, each eat, the `heat` it asks), None = the engine's count | **replaces** it: give 0 yourself when stopped or she fails; `occ` = `[{slot, nid, med, ah, world, failing}]`, `ah` None out of the world; no `now`; an exception is swallowed. The engine's count of some of them: `ECO.workers(None, hive, dev, ECO.row(kind), res, {dev["id"]: those})` |
| `eco_power(hive, dev, occ)` | pu made now | nothing is applied to it: no `sat`, no `mx`, no stop (1397) |
| `eco_reach(hive, dev)` | decks 1..3 a calm maker serves | else its own |
| `eco_puts = True` | only vine and cradle | your `work()` puts what `_adapt` (2786) puts until then |
| `session_s(H, hive, dev, slot, med)` | clock s, None = no end | converts a `cap_vol`; default from the row (devices.py:827) |
| `exit_t(H, hive, dev, slot, n, sm)` | clock time a goal is reached | goal sessions: `02_panel.md` |
| `session_done(H, hive, dev, slot, nid, n, sm, now)` | - | once a session, after her last `tick` or `bg` there; `n` None out of the world |
| `slot_ok(hive, dev, slot, sm)` | bool | optional, for places that are not alike (a healer's stool): may she have it; `sm` None = may the Cantor count on filling it |

`dev["pend"] = {res: units a gh}` replaces a row's `eats` for one device until you remove it (0 stops the taking).

| function | gives |
|---|---|
| `ECO.running(dev)`, `ECO.usable(dev)` | it works now: not broken, stopped or jammed (`dev.on`, `st.on`, `dev.jam`; `st.jam` only when it is `True`, a number there is your own mask of places); the hive may seat someone here: the same, but `st.on` False is no bar in a kind whose own `st0` rests with it off (`v_rest_on.py`) |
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
6. **The drift**: with `med_drift = False` the beat mends every held woman at the outside rates (plasma -.25, strain -.2, hoarse -.2, hush -.15, bone +.05 a day; `beat2.py:121`); your `in` comes on top. With `True` you must do it all yourself. `wip/wp28-b2` moves hush -.35, calls -.35, hb -.06, plt -.25, tone and titre too: move none of them back yourself.

### 2.8 Power

| band of its deck | bank | your kind | care kinds (`care=True`, shed 5) |
|---|---|---|---|
| FULL | from .6 | factor 1 | fed first, factor 1 |
| DIM | .3 to .6 | bank/.6 | 1 |
| SHED | .15 to .3, back to DIM at .32 | `eff_shed` <= 2: 0; others bank/.6 | 1 |
| RELEASE | .05 to .15 | as SHED, and each clock second one device lets its women go (own shed 1..4) | 1 |
| FAILED | under .05 | 0; every powered holder lets go | from the cells while they last |

- **You need no code for the bands**: `effort()` goes to 0, so nothing is made and nothing is done to her; she keeps her seat in DIM and SHED. The engine opens the holds in RELEASE and FAILED (`release_one` 2119); your release hook must never refuse. Show the idle machine (`st.run`, a loose rope), never a tighter one.
- The bank moves by (given - needed + a third of the surplus)/6 a gh. Shortfalls are met from the lumen cells down to the **care reserve** = 6 gh x worst care load/.05 cells (`care_reserve` 1329). A dark deck lights again when its bank reaches .1, 1 gh after deck 3 stands lit, or by a black start (charge 1.0, bank .2). With the cells dry, women leave the care and comfort kinds of a dark deck after .25 gh.
- **Shift clock**: A 00-08, B 08-16, C 16-24 (`alloc.SHIFT_H`); hour = (t/50 + 6) % 24. `session.kind = "shift"` is staffed by rosters, 8 gh. `shift_cut` stands until a restart at that Somnarium: `ECO.resume(dev, by, hive=hive)`, with `hive`.

**Fallbacks** (`_fallbacks` 3522; a flag with the tag behind it): water under .25 `water`; a cold ward `lamps` (the engine burns cells); a dark deck `blackstart`; torque under .3 `wheel` and `trays`; pneuma under .3 `walk`; sap under .25 `crank`. The framework acts on `blackstart` (the `spark` chore), `walk` (Drones carry crates) and `trays` (`collect`; hidden ones empty by themselves after 2 gh, loom 3). **`water`, `wheel` and `crank` are only flags: the machine that goes without brings the chore**, asking the line itself: `["hive.line.water", "<", 0.25]` by a Drone (drafts of vigil, shelfward), `["hive.line.torque", "<", 0.3]` by a Keeper at a third of the pace (carousel), sap under .25 by a Wright (shelfward). Needs one of these lines and can be worked by hand? Write it.

### 2.9 Sabotage, tags, repair, loot

`apply_effect` (panel.py:3970) calls `ECO.sabotage`; your `do_<verb>` runs before it and must not call it. No effect touches a body; the alarm is the panel's (one door, `raise_alarm`), a flash or a sound yours.

| effect | does | ends |
|---|---|---|
| `stop` | `st.on` False, `proc.stopped` | `restart` (chore), `ECO.resume(dev, by, hive=hive)` |
| `jam` | the same + `dev.jam` (and `st.jam` if the row has it) | `unjam` |
| `break` | `broken`; refused while someone is in it | regrowth (2.13; trap 5) |
| `line_zero:<line>:0` | emptied once (sap, flow to .2, rhythm to .3, water never under its reserve) | production |
| `line_zero:<line>:<h>` | held there for h; the machine runs on | h, or `ECO.mend` at a service |
| `line_zero:<line>@dev:<h>`, `@deck` | only this device's share (one deck's: the one the player picked with the verb's `ArgSpec.pick`, else its own) is missing; h 0 = until mended | the same |
| `line_zero:mainspring...` | `st.w` 0 | the same |
| `nerve_zero:<deck or @deck>:<h>` | nerve 0 there | h, or a restart at that Ganglion |
| `stock_spoil:<res>:<all, tray, flask, session, n>` | goods lost (`all` = this device's `stores`) | production |
| `stale:<ledger lexicon designs hands home reel alloc reading voice face>` | knowledge a little worse | relearning (`alloc`: never, trap 5) |
| `lockout:<h>`, `freeze:census:<h>`, `false_sum` | flags in `eco` | h; the next mission. Nobody reads the first two yet: ask `ECO.locked_out` or `eco["freeze"]` in your code |
| `shift_cut` | rosters stand | restart there |

- **Tags** (`ECO.tag` 3397): the deck, every line and stock the row *makes*, and all three decks + `line:power` if it makes power. They stay while the effect stands and .5 gh longer (a spoilt or looted stock up to 24 gh). While a tag stands the shortage is the player's work: no gate is relaxed, no woman added (`care_critical` 3563).
- **Who repairs**: Wrights through `chores.py`; `hive_hand` (devices.py:972) refuses the player, None and strangers.
- **Loot** (`take_loot` 3877): `take:tray` whole units, `take:hoard`, `take:<item>:<n>`; never under the care reserve ("reserve"), else "empty"; items in `LOOT` (economy.py:158). The panel does it all: you write only the row's effect.
- **Trays**: belts at torque .3 run (.4 + torque) x (.9 + .1 rhythm) blocks a second to the deck's gullet; deck 1's gullet is home; decks 2, 3 by capsule at pneuma .3 (.004 a crate of 6), else by hand (2, 3 gh a round). Goods on their way count in the needs, are not in the bank.

### 2.10 The Cantor: what your row tells it

It reads LIVE rows only (compiled in `alloc.py:736-811`). A decision: exits first, then the special allocations, then the needs of 2.3, highest want first; a score under .08 moves nobody, nobody is moved twice in 2 gh for a need.

| field | meaning |
|---|---|
| `session.kind` | `session`, `pass`, `appointment`: staffed by need, one woman at a time; `shift`: by the rosters; `stay`, `hold`: never by need (care, waiting); `transit` |
| `cap_h` | her end, gh. Without it (a volume, a goal) nothing ends unless your `session_s` gives clock s; the plans count 12 gh |
| `min_h` | no need, appointment or re-assignment takes her out sooner; exits and the vital floor do |
| `cap_vol` | nobody converts it for you: write `session_s`. A live kind with `cap_vol`, no `cap_h` and no `session_s` is refused when it registers |
| `entry` | the gate. A kind that draws (`med` with plasma, hb or plt `in` > 0) also gets `med.draw_h >= 24` by itself (`DRAW_RULE` alloc.py:148) |
| `stops` | any of these rules true: the Cantor never puts her in. **It stops nothing by itself**: `tick`, `bg` and `eco_units` must, by the same number. On a vital of the floor (`body.temp`, `blood_loss`, `spo2`, thirst, hunger) the stop must come before the exit |
| `exit` | `[(rule, (kinds or "@wants", ...), why)]`, first true rule decides; its kinds are tried only when it holds. A finished session without a true exit goes to rest or a pen |
| `fit` | score = gate x product(1 - w + w x aptitude) x (1 - .35 x min(2, n)) for each `hist` note x 1.15 (her best kind, or where she sits) x (1 - the way: .05 same deck, .12 other deck, .25 with pneuma under .3). A grade the ledger does not know well reads as the mean |
| `recovery` | `{treats, prio, rates}`: lowest `prio` first for a failing vital; never staffed by need. The row's `rates` are a game HOUR's, `dev_cradle.drift(med, hours, rates)` wants a game DAY's: x 24. Your `tick` and `bg` apply them |
| `doctrine.wants` | want x 1.3 in that hive, a floor of .3 while its product is under .9 of the cap, and `shed` + 1 |

**What a rule can see** (`v_exit_ctx.py`, `v_exit_dial.py`): `med.*`, `notes.*`, `held_h`, `hive.*` always. The rest has holes, so decide by `med.*`, or count with `CANTOR.note`:
- Of the device only `id kind deck hall slots free on jam fault broken`. An `exit` or `entry` by `dev.st.*`, `dev.proc.*`, `dev.tray`, `dev.wear` never fires (with `is False` or `!=`: at once), and `dev.p.<dial>` gives the hive's setting, never the player's. (Dead for this on the drafts of 12:00 UTC: murmur's `dev.proc.restless`, mimic's `dev.st.rec`.)
- `ah.*` reads **0.0** out of the world (`<=` rules fire at once, `>=` never): what leaves by an `ah.*` in the world needs `lower_end` or `CANTOR.ask_v2` in your `bg`. `["world", "==", 1]` asks where she is.
- `body.*` and `mind.*` out of the world: in an `entry` as a body at rest ("rested, warm" holds, "foul, afraid" does not), in `exit` and `stops` False.
- **A key that is not there**: `==`, `<`, `>` are False, but `is False`, `!=` and `not in` are True (`v_when.py`). The row check refuses that for `dev.proc.*`, not for a `dev.st.*` key your `st0` leaves out. `dev.st.on` missing reads True.

### 2.11 The Cantor: what you call, and when

| call | when | effect |
|---|---|---|
| `CANTOR.note(hive, nid, key, n=1, now=now)` | once per real event, never per tick | `strike open collude falter lie flaw scream escape`, `restless_h` (n = hours), `best` (`kind=`), `defy_with` (`partner=`). Any other key returns None; keys outside `NOTE_KEYS` in her notes are deleted |
| the hive's answers (`alloc.ANSWERS` 206) | | strike: lung; open: galvanic; lie: lexicon (fit x .65 each); collude: no Lattice for 3 days; flaw: mindseye x .5; scream, restless_h: to rest at once; falter: carousel, trust x .8; defy_with: the pair parted. Never a harsher place |
| `CANTOR.parted(H, hive, a, b, now)` | Yoke: a pair defiant for 1 gh of a shift (or `proc.defy = {"pair", "s", "shift"}`) | never paired again, both to rest |
| `CANTOR.cross_check(H, hive, dev, colluders, now)` | Lattice: a sum is finished | found with .15 x n/6: each noted, the sum lost; else `false_sum` |
| `CANTOR.heart_released(hive, dev, nid, now)` | Heart: your `on_free` in a handover | flow .25 for 60 clock s |
| `CANTOR.heart_stop(H, hive, dev, nid, why="cut")` | Heart: cut down with NO handover (it also notices by itself at the next decision) | units freeze 3 s, flow .1, decisions 1.2 x slower for 1 gh |
| `CANTOR.heart_flow(hive, dev, now)` | to draw an empty Heart | .25, .1 or None |
| `CANTOR.ask` (`ask_v2` 1858) | never: the framework's | "failing:<vital>" takes her to recovery at once; "done" at the next decision |
| `med["draw_t"] = round(now, 1)` | every kind that draws, at each draw | the daily budget. **Nobody stamps it on the preview**; our WP-28 (`wip/wp28-b2`) does it for every draw kind and refuses her for 24 gh ("drawn today"): then drop yours |

**Special allocations** (cantor.py:1310-1640) read these, so keep them exact: Thorn `med.dose` `{n, t, peak, press, bar}` (`t`, `peak` clock s; called at the peak +- 12 gh, once a dose: you set `press`); Bloom `med.mob` `{n, t, last, bar}` (tonic .2 gh, called back 48 gh after `t`; `med.marrow` = hours since `t`/48; the next tonic 20 days after `last`); Consoler (fear .6 in the world near a free alcove, back afterwards); Carousel (newcomers, then readings older than 3 days); Heart (next one chosen 1 gh before the cap; rested, fed, warm, nerve .5, held 2 days; never relaxed); Yoke pairs (a tie of .5 or kin, both rested).
**The end of a session**: `ah.end_t` in the world, `taken.end_t` out of it, always a clock time. It is only ever lowered, to the tenth of a second below (`devices.lower_end` 911). At the end `session_done` once, then the Cantor's move; no move within .5 gh: her restraints open and she is set down ("bound"; recovery kinds are exempt). A goal reached: lower her end to now, that is all; `exit_t` tells the panel when it will be. `Devices.new_session` is only for the kind's own next round.

### 2.12 Chores (`chores.py` on `fp/wp23`; `F/runs/wp23/interface.md`)

A row: `{"job", "caste": (...), "when": rule, "w", "dur" clock s, "needs": {res: n}, "fn", "unseen_h", "claim": "dev", "boost"}`. `w` from 1.2 brings a Wright from another deck; `unseen_h` = gh open before it happens out of sight (None: never), if one of the caste lives, nobody sits there in the way and the player is over 80 m away or on another deck.
- **You get for nothing** (gen 2): `repair` (clotsilk 1, plates 1; + 1 gem for dynamo galvanic ignition vigil orrery; + 1 silk for ganglion lattice mindseye mirrorhands memory vigil), `regrow` (bloom 1, clotsilk 2), `service` if the row has a sabotage verb or dials (every 48 gh, or found sabotage), `collect` if it has a `tray`. **You write rows for** `restart` and `unjam` (as in the skeleton: rows, no code; without them a stopped machine stays stopped) and your own jobs (`refill`, `turn`, `scrape`, `elute`, ...).
- `fn(self, H, hive, dev, by=None, ...)` does the effect and returns True; `chores.do` checks the hand first and spends `needs` after. **Never check `by`, never draw the needs yourself.** Goods it takes out are *returned* (`[items]` or `{"n": {res: x}, "q": [items]}`), not stored. An own `restart` or `service` method runs first, then `ECO.resume` or the service round (found alarm, `ECO.mend`).
- `needs` may name stocks, stored lines and `core` (a gem or a geode), not `hoard` (never met today; `kits`).
- `when` sees the whole device (`dev.st.*`, `dev.proc.*`, `dev.tray`, `dev.jam`, `dev.fault`..., `dev.p.<dial>`: as the player left it, else the hive's setting); clauses on `med.*` or `ah.*` are asked of everyone in the machine. A broken machine has only `regrow` open. **Nothing may be open at birth**: `is False`, `!=` and `not in` of a key you have not written yet are true (2.10); set a clause beside them that fails on a new machine (`["dev.occ", ">", 0]`). For a stopped machine `["dev.st.on", "is", False]` and `["dev.proc.stopped", "is", True]` are both right.
- The Censer's keeper breathes in it through a `breathe` row; Throatway and Carillon keep the names `send(H, hive, dev, slot, to, by)` and `play(H, hive, dev, pattern, by)`.

### 2.13 Growth, wear, doctrine, how many there are (`growth.py`, `hive2/table.py`)

- **Wear** a gh = (.3 + .7 x activity) x (1 + .5 x (1 - rhythm))/288, double on a deck dark for a day: about 12 working days to a fault. A fault halves `mx` (held at .6), is repaired unseen after 1 gh and breaks the machine after 2 days: its women are moved, `regrow` after 2 gh, half a day of work; `st`, `proc`, `up`, `wear` start new, so `st0` must be a sound machine. You write nothing.
- **Only live kinds grow** (the bottleneck's maker, `GROW` 0 = never): bloom 3, plates 6, silk 2, a core, a design (or x 1.5); 1 day; 4, 6, 8 a hive, 2 a kind. Bloom's cap is 2 until a bed adds 3.
- `BASE` (table.py:26) counts small/medium/large, `PLUS` by doctrine, `SLOTS2` (70) places: vigil 6/10/14; throatway 4/6/8; bellows, consoler 2/3/4; shelfward 2/4/6; somnarium 2/3/5; ganglion 3/3/5; orrery, thorn, palate 1/2/3; censer, spinneret, yoke 1/2/2; bloom orchard arbour galvanic lavage murmur mimic 1/1/2; the rest 1/1/1. A small hive has one of you: your failure is its shortage.

## 3. What the tests enforce

All with `cd $W && PYTHONDONTWRITEBYTECODE=1 python3 -B`; over a few seconds through `$F/plan/bin/hrun <your id> light 300 ...`.

| command | judges your kind by |
|---|---|
| `tests/test_hollow_kind.py --kind <key> --only U1,U2,U3,U5,U8,U9,U-E,U-C,OWN` (on the preview since 10:54) | U1 `st0` = the row's `st`; U2 med fields move at `in` a gh (.005 or 10 %) and no others; U3 two days at x 20; U5 goods counted home; U8 one 1200 s step = 1200 of 1 s (.01); U9 no record I/O before the end; OWN your `tests/kinds/<key>.py`; U-C as the castes' gate |
| ... `--only U-E`: the economy | every place full of fit women, its chores done meanwhile, over 1 to 30 gh: each number of `makes` and `eats` x **places** at 2 % (2.5; a 0.0 is "by the event": your own file counts it); DIM x .75, SHED 0 or bank/.6, care 1; half a stock: half the goods; half a threshold: none; **at each `stops` rule nothing goes further and nothing is made** (or your file says why: `GOES_ON = {res: "why"}`) |
| `tests/test_hollow_castes2.py --kind <key> --unit` (`fp/wp23`) | every chore: closed at a sound new machine, opens when true, player, nobody and strangers refused, missing goods spend nothing, closed afterwards, unseen only out of sight |
| `-c "import sys; sys.path.insert(0,'tests'); import test_hollow_economy as T; T.sec_e10(); sys.exit(bool(T.FAILS))"` | E10 over **all 47 rows**: known resources, everything eaten is made and everything made is used |
| `-c "...; import test_hollow_cantor2 as T; T.f2_answers(); T.a12_live(); ..."` | F2: no answer sends her to a harsher place; A12: a decision within 3 ms (1.2 now) with your row live |
| `tests/test_hollow_registry.py` | the row's strict form, one Kind a row, your kind in every shared registry; 0 failures on the preview (12 at 4bf2378: merge first) |
| `tests/test_hollow_floor2.py --kind <key>` (`wip/wp28-b2`) | the vital floor with your `stops exit med session recovery`: `01_server.md` |
| `tests/test_hollow_economy.py`, `_econz`, `_background`, `_logistics`, `_growth`, `_cantor2` whole | nothing of yours by name (fixed lists: `EQ_KINDS` test_hollow_background.py:548; growth U6: only live kinds grow; the Staffing meter at 625 loops `devices.KINDS`): run them before the last gate |
| `tests/hivetwin.py --self-test`; in your file `hivetwin.check(H, hid, lever, secs)` or `bed.twin(halted=True)` | no sabotage, care act or stop leaves anyone in the hive worse off (plasma, strain, hoarse, hb, plt, tone .005; hush .01; held hours .05). The self-test has 1 red on the preview (repaired on `fp/integ`) |
| `tools/hollow_economy.py --size large --doctrine <one that wants you> --days 30 --seed 3 --out <outside the repo> [--as-live <key>]` (`fp/wp29`) | the balance: your line or stock neither starves nor floods. `--as-live` runs a row before its class exists; run again into the same directory and the page's last line says what your change moved |

The equality tolerances to beat in your own file (EQ): over a day at 1, 20 and 120 s beats stocks 1 %, bank and lines .01 (remote .05), lumen .1 (1.0), her med .005 (.03). `test_hollow_economy` registers a stand-in under the real name `galvanic` (98): do not test that kind between `register_standins()` and `forget_standins()`. There is no `--kind` in the economy, background, growth, logistics or Cantor suites (the plan names `test_hollow_cantor2.py --kind`; it does not exist).

## 4. Traps

1. **It eats twenty times too much, or leaves debts.** The row's number is an event's, the settle takes it per woman-hour (2.5). 0.0 in the row, pay with `needs` or `ECO.draw`.
2. **A line is twice as high as it should be.** `work()` put a line the settle makes already. Never `LG.put` a line named in `makes`.
3. **Goods come from a machine that stands, or from a woman who has stopped.** `eco_units` replaces the engine's count: give 0 when stopped, out of supply or she fails. Without it, a woman at her `stops` is counted on (pneuma, heat, salt), and a machine short of torque makes nothing and **goes on eating salt and water** (economy.py:2682; `v_idle_eats.py`: .2 salt and .4 water a gh while it stands). The skeleton's six lines cover all of it.
4. **Near and far do not match.** Causes met so far: `if rate > 0` instead of a share (strain .110 for .104 after a starving day: the gate is red, `v_rate_gt0.py`); rounding inside the rule; `H.now()` in a long step; a loop over seconds; a limit not cut inside the step; goods still riding counted as lost (use `LG.pipeline`).
5. **`stop` drains a line, `break` does not.** With its only maker *broken* a line counts as "not made here" and freezes for good: after 48 gh torque .6 (broken) against 0 (stopped) (economy.py:1129, 2438; `v_broken_line.py`; reported). Test the cascade of your sabotage with `stop`. Reported too: `stale:alloc` never ends (3821, cleared nowhere).
6. **`st.on` used for "somebody works here".** It is the hive's switch: while it is there and falsy `running()` is False and she makes nothing until your own code writes it. Leave it out of `st` and `st0` (missing = on; `stop` and `ECO.resume` write it) and publish work under another key (`run`).
7. **After a restart it still stands, or a grounded nerve stays.** You set `st.on` alone. Call `ECO.resume(dev, by, hive=hive)` with the hive; a held line needs `ECO.mend` (the `service` chore).
8. **A chore pays or stores twice.** `fn` drew its `needs`, or put away the goods it should return.
9. **A chore is open the moment the machine is built.** A supply starts empty, or the rule says `is False` or `!=` of a key that is not there (2.10, 2.12).
10. **The exit never fires, or fires for everyone out of sight.** It reads `dev.st`, `dev.proc` or `ah.*` (2.10). Use `med.*`, or a `note`.
11. **The Lexicon learns nothing.** `learn("lexicon" | "home" | "hands", x)` needs the town or the skill as `sub`. Knowledge decays by `kits`' settle, never by your code.
12. **Goods vanish.** The tray is full (belts under torque .3, or a harness without `logi.beat`), or the bank is at its cap: look in `eco["stats"]["spill"]`. A fluid named in `tray` never lands there.
13. **SHED does not stop it.** In a hive whose doctrine wants your kind it sheds one band later. Test with a neutral doctrine and with yours.
14. **"A fault halves it" fails.** `mx` is held at .6 from below, the half is seldom reached.
15. **Your sabotage starves two decks and the Cantor adds women.** A machine that makes power must have `power` in `makes`, or its tags reach its own deck only and the shortage looks like the hive's own.
16. **A woman is still in her place after her goal.** The goal must lower her end (`devices.lower_end`), not only stop the work. It rounds down and never raises an end.
17. **"She did not come back to my machine".** Freed, returned and rescued women go to rest, never to work; recovery kinds never take a healthy one. Seat her in your test yourself.
18. **A nerve or a strike works only when watched.** The settle reads `ah.ns` and `ah.strike`, and out of the world there is no `ah`: nerve .40 watched, 1.0 not (`v_more.py`). `kits` brings the hook `eco_signal`; keep a level that lasts in `sm["med"]`.
19. **The beat gets slow.** `ECO.put` outside the settle costs 8 to 41 µs: once a turn in `work()`, never per woman and tick. The near beat has 3 ms for the whole hive.
20. **A check of yours flickers.** Measure over whole beats and at least 2 gh, after a first settle (it spills the founding surplus); a tag needs .5 gh and one beat to lapse.
21. **A wounded alien makes women work.** Never let a fight, a mending or an alarm raise what the hive needs of them. Never read a tag's `by` to tell an alien who did it.
22. **An exception in an `eco_*` hook is silent today**: your kind quietly runs at the row's default. Call the hook once directly in your own test.

## 5. Checklist

- [ ] every number in `makes` and `eats` is per working woman and gh; the rest is 0.0 and paid at its event (2.5)
- [ ] lines come from the row alone; `work()` puts stocks, `ECO.learn` with its `sub` teaches knowledge
- [ ] sap, pneuma, charge I need: `ECO.level` asked first, `ECO.draw_line` paid
- [ ] `eco_units` is 0 when stopped, out of supply, short of its line, and leaves out a woman at her `stops`; `None` otherwise
- [ ] `st0` gives exactly the row's `st` (no `on`), supplies full, no chore open
- [ ] one function changes her body; `tick` and `bg` call it with the same worked hours; no rounding, no loop, no `H.now()`
- [ ] every limit inside a step is cut: supply, goal, her end, cap
- [ ] `stops`, SHED, stop and jam: nothing is done to her, she sits, she is never held tighter; DIM: all of it slower by the same factor
- [ ] `med` lists every field that moves, with `in` a gh and `cap`; `med_drift` False unless I do the healing myself
- [ ] draws: `med.draw_t` stamped (until our WP-28 (`wip/wp28-b2`) is in); second draw in a day impossible
- [ ] `session` has a `cap_h`, or `session_s` gives clock s; a goal calls `lower_end`; `session_done` runs once, also with `n` None
- [ ] `entry`, `exit` read `med.*`, `notes.*`, `held_h`, `hive.*` (a `body.*` clause counts in the world only); the exit's kinds are gentler than mine
- [ ] `fit.apt` names a grade that makes sense for the work; `hist` my own notes
- [ ] `note` once per event; pairs, sums and hearts reported with 2.11's calls
- [ ] chores: `restart`, `unjam`, mine; `fn` returns True or goods; needs not drawn by me
- [ ] each sabotage: effect key from 2.9, ends by a chore, tags right, the twin shows nobody worse off
- [ ] loot leaves the care reserve; nothing of hers is hive goods
- [ ] care kinds: `care=True`, `shed` 5, a dark deck keeps her while cells last
- [ ] `U1 U2 U3 U5 U8 U9 U-E U-C OWN`, castes `--kind`, E10, A12, twin: green on my tree
- [ ] the stub's numbers I changed are in `doc_delta.md` and in `docs/hollow-kinds/<key>.md`

## 6. What is still moving (12:00 UTC)

Look at `READY.md` in `$F/runs/kits`, `kitd`, `kitp`, `kitm`, `kitc` (what has landed, item by item), merge `factory-next`, run section 3 again before your last gate.

| branch | what will change for this section |
|---|---|
| `fp/wp30` 35c970b | the v2 beat in the game: dispatch, `init_eco`, `logi.beat` and `after_beat`, `on_block_broken` |
| `fp/wp23` 143a88d | `chores.py`, the castes, the unseen hand, crowns that grip x (.7 + .3 nerve) of their deck, `test_hollow_castes2.py --kind`; the names in 2.12 are final (`F/runs/wp23/interface.md`) |
| `wip/wp28-b2` 56c0c1d | `F/runs/wp28/interface.md`: `med.draw_t` stamped, a second draw a day refused; drift of all deficits, calls, tone, titre in closed form (`tone_r` is the framework's; a kind that names `tone` in `med`, or raises it by `recovery.rates`, moves it itself); `recovery_for(need, gen, bleeding)`; injuries at work `med["inj"]` (labour kinds refuse her: "hurt") |
| `fp/kits` | in the preview since 10:47: `ECO.usable`, `st.jam` as a mask, `body.*` and `mind.*` in entry rules out of the world. To come: hook errors reported; `eco_signal`; knowledge decay and its readers; `may_arc` for a planned launch; hoard in `needs`; `ECO.put` of a line refused; `eco_units` asked only while it runs; `stale:hands:<skill>`, `stale:lexicon:<town>`; `growth.wear(...)` |
| `kitd` 607cd08 | in the preview since 11:45: all that 2.6, 2.10 and 2.12 say of `slot_ok`, `dev.p.*`, `world`, keys that are not there, `lower_end`, `session_done`; a held body steps 10 clock s at most; a crown comes off at every way out; a kind whose module fails to load stands as a dead husk |
| `fp/integ` a239b43 | exact hours for women who change places; heat as the mean of the beat for the settle's own makes; bounds at their clock time; a kind with `med_drift=True` moves her body itself |
| `fp/wp31r` 7adb5dd | in the preview: the whole runner, `--self-test`, `REACH["woman"]` and `["bed"]`; `--world` to come |
