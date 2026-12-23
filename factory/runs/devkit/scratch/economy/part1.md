# 03 The hive's body: economy, logistics, the Cantor, chores, growth, far hives

For these fields of `kspec/<key>.py`: `draw idle needs_power shed makes eats stores heat mult tray`, `session entry exit fit med stops recovery`, `chores`, `doctrine`; and for `work`, `tick`, `bg`, `session_done` and the `eco_*` hooks in `dev_<key>.py`.
Read on `factory-next` 4bf2378. Every number was read (`file:line`) or run (the demo, or `DK/scratch/economy/v_*.py`); what I could not check says "(unverified)".
`F` = `/tmp/claude-0/s/700943689241/scratchpad/factory`, `DK` = `$F/runs/devkit`, `W` = your worktree. Bare `.py` names lie in `sentient/hollow/`. `ECO` = economy, `LG` = logistics, `BG` = background, `CANTOR` = cantor.
1 game hour (gh) = 50 clock s, 1 game day = 1200 clock s, day 0 begins at 06:00. A rate without a unit is per game hour.

**Nothing of this runs in the game yet.** `manager._hive_beat` still runs the v1 beat for every hive; WP-30 will send `gen == 2` hives to `beat2.run`. Until then a kind's economy lives only in the stand-in hive of `tests/hollowstand.py`. In a gen-1 hive `ECO.is_v2` is False and `made`, `put`, `draw`, `learn` give 0.

**Three rules carry most of this section:**
1. **The settle reads a number in `eats` or `makes` as "per working woman and game hour".** Many rows mean something else by it ("a cycle", "a transfusion", "a beam": *How the rates are read* in `docs/hollow-kinds/<key>.md`). Then write 0.0 in the row and pay at the event. Table 2.5 says which rows.
2. **Lines are the engine's, stocks are yours.** The settle makes torque, calm, heat, sap, pneuma, charge, water and power from the row; your `work()` puts the stocks and teaches the knowledge. A line you put yourself counts twice.
3. **One function changes her body**, over the hours really worked; `tick` and `bg` both call it.

**The ten-minute path**: (1) read your row, its page and your line in 2.5; (2) copy the shape of `DK/demo/economy/dev_demo.py` into your stub; (3) fill what all 33 stubs leave empty: `session entry exit fit med stops recovery chores verbs effects`; (4) copy `kinds_demo.py` to `tests/kinds/<key>.py`; (5) run section 3; (6) go through the checklist.

## 1. The skeleton (proven)

    cd $W && PYTHONDONTWRITEBYTECODE=1 python3 -B $DK/demo/economy/run_demo.py             # everything, 5 s of CPU: ALL OK
    ... run_demo.py runner      # one section: flows bg equal watched starve power sabotage loot chores cantor twin own runner

It reads the preview; `HOLLOW_TREE=$W` reads your tree. What the preview lacks (`chores.py`, the per-kind runner) it loads out of `fp/wp23` and `fp/wp31r` in memory.

`demo` is the Reed Bench: two women wind reed cord on a slow spool, the belts carry the cord away, the spool's fan breathes a little into the air ducts, and every forty cords a Wright fits new reeds. The economic half of its row (the whole file: `dev_demo.py`, 132 lines):
```python
draw=0.01, idle=0.004, needs_power=True, shed=2,          # pu a woman, pu while it stands; shed 2: off in SHED
makes={"silk": 0.5, "pneuma": 0.03, "heat": 0.02},        # the FIRST key is the main product (the allocator's)
eats={"salt": 0.1, "water": 0.2, "torque": 0.3},          # a stock, the cisterns, a line read as a threshold
stores={"silk": 10.0}, heat=0.005,                        # +10 to the silk cap a device; pu of warmth it wants
mult=("rhythm", "tone", "heat"), tray={"silk": 4},
st={"on": 0, "tray": 0, "run": 0.1, "reed": 0.25},        # what the tile shows, and the step worth telling
session={"kind": "session", "cap_h": 30.0, "min_h": 2.0}, entry=[["med.strain", "<", 0.25]],
exit=[([["med.strain", ">=", 0.55]], ("cradle", "berth"), "tired")], stops=[[["med.strain", ">=", 0.6]]],
fit={"apt": (("med.grade.stamina", 1.0), ("calm", 0.2)), "hist": ("tired",)}, med={"strain": {"in": 0.02, "cap": 0.6}},
chores=[{"job": "restart", "caste": ("wright",), "when": [["dev.st.on", "==", False], ["dev.jam", "is", False]], "w": 1.25, "dur": 4.0, "fn": "restart", "unseen_h": 3.0},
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
def on_her(med, h):                                # THE rule on her body over h worked game hours; never rounded
    v = f_(med.get("strain"))
    if v < STRAIN["cap"]:
        med["strain"] = min(STRAIN["cap"], v + STRAIN["in"] * h)

@register                                          # (devices.register, dev_basic.from_spec: the row must exist)
@from_spec
class Demo(Kind):
    kind = "demo"
    def st0(self, dev):
        return {"on": True, "tray": 0, "run": 0.0, "reed": 1.0}      # exactly the row's st keys; "on" is the SWITCH
    def tick(self, H, hive, dev, slot, n, ah, dtc, now):             # her, in the world
        on_her(med_of(n), effort(hive, dev) * dtc / GH)
        return []
    def bg(self, H, hive, dev, slot, nid, sm, dtc, now):             # her, out of it: the index mirror only
        on_her(sm_med(sm), effort(hive, dev) * dtc / GH)
    def session_done(self, H, hive, dev, slot, nid, n, sm, now):     # once, at her session's end (n None out of the world)
        CANTOR.note(hive, nid, "best", kind=self.kind, now=now)
    def eco_units(self, hive, dev, res, occ):                        # standing still: nothing made, no salt and no water taken
        turns = reeds(dev) > 0.0 and ECO.level(hive, "torque", dev) >= ROW["eats"]["torque"]
        return None if turns else 0.0                                # None: the engine's own count
    def work(self, H, hive, dev, dtc, now):                          # the device, once a turn, whoever sits there
        st, pr = dev.setdefault("st", {}), dev.setdefault("proc", {})
        if ECO.is_v2(hive):
            left = reeds(dev)                                        # the turn is cut where the supply gives out
            q = min(ECO.made(H, hive, dev, "silk", dtc / GH, occ=BG.occ_of(H, dev)), left * REED_N)
            if q > 0:
                LG.put(hive, "silk", q, dev)                         # into the tray; a full tray spills
                pr["reed"] = max(0.0, left - q / REED_N)
        st["tray"] = int(f_((dev.get("tray") or {}).get("silk")))
        st["reed"] = round(reeds(dev) * 4.0) / 4.0
        st["run"] = round(effort(hive, dev), 2) if any(dev.get("occ") or ()) else 0.0
        return shown(dev, ROW["st"])                                 # True: tell the browsers
    def string(self, H, hive, dev, by=None):                         # the chore's fn: chores.do saw to `by` and the resin
        dev.setdefault("proc", {})["reed"] = 1.0; dev.setdefault("st", {})["reed"] = 1.0
        return True
```
(`f_`, `med_of`, `sm_med`, `shown` come from `dev_cradle.py:61-266`.) Restart, unjam, repair, regrow, collect and service need no code: `chores.py` does them.

**What the run proves** (4bf2378):

| section | result |
|---|---|
| `runner` | `test_hollow_kind.py` U1 U2 U3 U5 U8 U9: 20 ok, 0 failed (1 skip: the layout places no `demo`) |
| `own` | `kinds_demo.py`: rates, DIM, short torque, the last reeds, the chore, the halted twin: 10 ok |
| `equal`, a day at 1 s / 20 s / 120 s beats | fed: silk +23.109 / 23.110 / 23.115, strain .3496 / .3500 / .3500; salt runs out: silk +33.76 / 33.87 / 33.88 |
| `watched`, 6 gh | two women in the world or out of it: silk 5.671 both, strain .1397 / .1379 |
| `starve` | no salt: no cord, the women stay seated, strain falls .0900 to .0733; both Stairs stopped: torque .078, the bench stands and eats nothing, back within 2 gh |
| `power` | bank .80 full rate 1.018; .45 DIM .763; .22 SHED 0 (in a labour hive .373: the doctrine wants it); .10 RELEASE and .02 FAILED: both women out within 10 clock s |
| `sabotage`, `loot` | tags, refusals (player, None, stranger), restart, unjam, pinch and its mend; care reserve: 1 cell "reserve", 5 cells gives 3 |
| `chores` | the castes' own check `kind_chores("demo")`: 52 checks, 0 failed; without a Wright still halted after 4.8 gh, with one restarted unseen |
| `cantor` | two rested women seated within 4.4 gh, the strained one is not; at strain .58 she is in the cradle 1.2 gh later |
| `twin` | the bench halted: 0 of the hive's women worse off in any field |

## 2. Reference

### 2.1 Who calls what, when

`beat2.run` (`beat2.py:54`): (1) `BG.ready`: turns due are worked, moves due land; (2) `ECO.settle` in closed form over the beat, then the dark decks' moves; (3) reach, the alarm's decay; (4) the device cursor: your `work`, then your `bg` for each woman out of the world; (5) `growth.step`, `cantor.advance`, the unseen hand, moves, `cantor.decide`; (6) sounds, social life, the gallery, the drift of the held.

| cadence (`background.py:100-116`) | when | a beat | the Cantor decides every |
|---|---|---|---|
| near | the player within the hive's bounds + 60 blocks | 1 clock s | 30 clock s |
| far | within 1000 blocks | 20 | 40 |
| remote | beyond | 120 | 120 |

- **`work(H, hive, dev, dtc, now)`** gets the clock s since this device's last turn: about 1 near, 20 far, 40 (3 x 40) remote with a woman out of the world in it, 120 without, up to 1200 in one step (`work_one` 361: steps = round(dt/20) held to 1..3; power makers and makers of cells take a turn every 20 s, at most 12 a beat, `turn_steps` 512). Every device is worked at least every 20 clock s.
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

- Founding values (`LINE0`, economy.py:144): torque .5, sap .7, water .6, pneuma .6, rhythm .6, flow .7, temper .3, charge .5, brine .6, heat .8, nerve 1, calm .3. **With no producer built a line stays there**: no leak, no need, no fallback. The same happens when its only producer is *broken* (4.5).
- `rhythm`, `flow`, `temper`, `nerve` follow the formulas above; the number in the row is ignored.

### 2.3 Stocks, counters, knowledge (`ECO.stock_of`, `cap_of`; economy.py:147-152)

"Wanted until" is the target the need vector fills towards (`_targets` 2872); need = (T - stock - .8 x goods on their way) / T, 0 from 90 % of the cap, 1.0 while a debt stands.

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
- **Care reserve** (`ECO.reserve_of`, economy.py:969): what a non-care draw or loot can never take: lumen 6 gh of the worst care load, gel, salt, haem 6 gh of the care kinds' use, water 15 % of the cisterns, anything else 0.
