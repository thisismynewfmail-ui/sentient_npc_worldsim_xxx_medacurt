# WP-28 the floor, recovery, med v2, injuries: the interface (for WP-23, WP-29, WP-30 / wp30b, D1.6 throatway, kits, wp31r, every device package)

Branch `fp/wp28` (local; its GitHub copy is `wip/wp28-b2` - `wip/wp28` there is somebody else's). `D` = `sentient.hollow.devices`, `KS` = `kindspec`,
`DCR` = `dev_cradle`, `H.devices` = the live `Devices`. Clock seconds everywhere; 50 = a game hour (gh), 1200 = a game day.
State Dec 24: everything below is built, committed and proved by `tests/test_hollow_floor2.py`. Merged with factory-next at 3076f61c.

## 1. The `tended` record (audit D1(a)): the floor stays on a woman it let out

`n.d["tended"]` in the world, `sm["tended"]` (the index entry) at every tier; read it with `D.tended(H, who)` (an NPC, an id or a record) -> the dict or None.

    {"v": the vital she was let out on ("blood" "water" "food" "air" "cold" "heat") or None (power failed / her session's bound: her body was well),
     "why": how she came out: "floor" | "power" | "bound", or any other way out while her body was failing ("freed" "rescued" "gone" "intake" "escape"),
     "t": clock time, "hive": id, "dev": device id, "kind": its kind,
     "to": the recovery device a Keeper was last sent to take her to (id) or None, "ot": clock time the hive was last asked,
     "top": {vital: most it may come to} - the guard's own, only for what was past its hard mark when she came out}

* **What it is not**: no hold, no procedure, no lock. She may get up and walk; anyone may lead her away. `n.d["ahold"]` is gone, `taken.stage` is "loose".
* **What it does** (the framework, `Devices.step` after every step of her body; nobody else has to do anything): no vital past its hard mark (or past what it was when she was let out), no step
  that could reach a lethal line, the wounds she came out with bound and held; inside the hive's walls her core eased into the halls' band, hunger and thirst eased under 0.45. Wounds
  somebody else gives her afterwards are theirs and bleed as any wound does.
* **It stays on her while she is led, slung, called, and while she rides a passage kind (Maw, Throatway capsule)**: do not clear it, do not re-make it. A passage kind may hold her although she fails.
* **It ends by itself**: in a recovery device; in any other device, a pen or a stand once her body is clear; when she is no longer the hive's (escaped, freed out of reach); at her death.
* **The hive is asked by the framework**: while her body is failing (and she came out by "floor", "power", "bound", "gone" or "intake": `D.FETCHED_OUT`) an order for a Keeper stands in `hive["orders"]`:
  `{"id": nid, "to": <recovery device id>, "why": "failing", "t": now, "prio": 3}` - her own deck first, then the kinds in ECONOMY 8.2's order for that vital, then the nearest; two let-out women never
  get the same last place, and only places its kind would give her count (`slot_ok`). It is renewed (only its `t`) every 30 clock s while its device can still take her or a Keeper has claimed it
  (`by`, `bt` < 90 s); never dropped from under a Keeper; made again when its device was filled, broken or went dark. None free: no order, asked again every 30 s, and she stays tended. The Cantor's
  own orders for the floor read `why: "failing:<vital>"` (and `"failing:injury"`, section 5): test with `str(o["why"]).startswith("failing")`.
* Nobody holds her (freed, rescued, escaped) but her body is failing: the guard stands, no order.
* **Out of the world** (nobody sees it) she is moved to the best free recovery device at once (`put_record`), else asked again every 30 s.
* A captive coming back into the world is told on her very first tick what the index kept while nobody saw her (`Devices._back`): her med record and whether she is tended.
* **For WP-23**: never a recapture of a tended woman (`HollowSubdue`, a lash, a crown): fetch her by the order (lead or sling). `C.reserve_keeper` / the capsule: nothing of mine to call. **For wp30b (audit D1(b))**: outranking and
  crossing decks is yours and WP-23's; the order above is the one to serve. The guard needs `H.inside(hive, pos, pad)` (the manager has it) and `Devices.step(dt)` once a tick (as today).

## 2. Letting out and recovery

* `Devices._let_out`: moved on at once (`transfer`) only to a free recovery device **on her deck within 24 m** (`D.LET_OUT_R`) that treats the failing vital; else set down beside the device (`release(n, "floor")`) + section 1.
  All of the floor's releases go through `Devices.release` / `release_record` with why "floor" ("power", "bound"): so through `_crown_off`, `give_back`, `on_free`.
* `Devices.recovery_places(hive, vital=None, nid=None, frm=None, near=None, body=None)` -> free device records, best first (frm: the device she is in, or a position). Skips broken, switched off, dark decks, a berth without power.
* `KS.recovery_for(need, gen, bleeding=False)`: ECONOMY 8.2's order; `need="vital"`: kinds that treat any vital of the floor (never the Somnarium). A kind appears as soon as its row is `live` with a `recovery` field; a hive
  only gets kinds of its own generator.
* A recovery kind's row: `recovery={"treats": (...needs of KS.NEEDS...), "prio": n, "rates": {med field: per gh}}`. Its own `tick`/`bg` applies the rates: `DCR.drift(med, hours, rates)` with per-game-day rates.
* **What a hook may never do** (`run_hook` / `hold_marks` put it back, count it in `D.GUARDED` and say it once): a vital past its hard mark, a wound, a bleeding, a break, a burn, an infection, an organ harmed, poison, drink, her
  bone under `DCR.BONE_FLOOR` (0.6), pain in an intimate part, a death. And in a factory hive the framework holds every med field your row's `med` names to the row's `cap` after each step (`_row_caps`).

## 3. Med v2 (`dev_cradle.drift`): what is moved for you, and what you must not move

* `DCR.OUT` / `OUT_BODY` per game day (a kind with `med_drift = False` gets it from the beat, held or not; with `med_drift = True` you call `DCR.drift(med, hours, DCR.OUT_BODY)` in the world, `DCR.OUT` out of it):
  plasma -0.25, strain -0.2, hoarse -0.2, hush -0.35, calls -0.35 each, hb -0.06, plt -0.25, tone (below), titre (below), a broken bone +0.72 (section 5), bone +0.05 (out of the world).
* **tone**: starts at 0.8 in a factory hive; the framework writes `med["tone_r"]` (its rate a game day where she is held, `KS.tone_day(kind)`: 0 in stasis or when your row's `med` names `tone`, your `recovery.rates.tone` x 24, -0.02 for
  crowned / walking / working kinds, -0.1 for the others) and takes it off when she leaves. You never write `tone_r`; you may raise `tone` (the Drover).
* **titre**: a kind writes only `med["dose"] = {"n", "t", "peak", "press", "bar"}` (and may keep its dose times in `dose["ts"]`): see 3.1.
* **hush, calls** (audit D7): of its two ways (a cap at 0.45, or -0.35 a day) the fade is the one built: even a full one is gone within three days of her release (1.0 / 0.35 a day), in a niche as well. No cap: the Carillon's walk and
  captive_mind read them as they stand (0.35, 0.5). `calls` = {pattern: 0..1}, raised by you, at most 1.0; one at nothing is struck out.
  Who teaches the bells: the Calling Carillon alone (`dev_carillon._minds`, 0.04 a gh to whoever lies in a cradle, 0.02 beside a Consoler). The cradle only keeps them (no fade in its vapour): do not add a second teacher.
* **draw_t** is stamped by the framework on every step in which a draw kind's (`KS.draw_kinds()`: a row whose `med` raises plasma, hb or plt) procedure raised one of the three - in the world and out of it. You write nothing. `put` and
  `put_record` refuse a draw kind within 24 gh of her last draw of any machine: refusal word `"drawn today"`; the allocator's `DRAW_RULE` is the same clause.
* Deficits in the body, wherever she is (framework): energy at most 1 - 0.6 hb (hb counted to 0.25), her wounds bleed x (1 + plt) (plt to 0.35), never past the floor's clear mark.
* Free again, everything fades in closed form (`DCR.fade`, `med["ft"]`); taken again it is closed at that moment (`DCR.retaken`). Nothing for you to do.

### 3.1 titre and the Thorn (answer to d4-thorn's needs)
`panel_math.thorn_titre(dose times, now)` is the curve. While `med["dose"]["ts"]` is set and her hive stands the drift leaves `titre` alone: the Thorn's `work()` writes it for every woman of its hive. A dose without `ts` runs by the days her
body lived since `dose.t` (the same curve). Freed: `DCR.fade` reckons it, by `ts` when there is one, -0.05 a day after its peak.

## 4. `tests/test_hollow_floor2.py`: every device package's floor gate

    python3 -B tests/test_hollow_floor2.py --kind <key>[,<key>]   the gate, live or not (a stub's row is run as if live); also --kind live | all
    ... --only F-Z            one section again (--list names them); --profile pale,cold: these bodies alone
    ... --seed <n>            the women and dice of a failed run again (also FUZZ_SEED=<n>); without it the seed is the date's
    ... --self-test           every rule of the floor taken away, one at a time: its check must turn red
    ... (no argument)         the suite: the 14 first kinds and the framework's own sections, about 30 s of CPU
    ... --full                nightly: every live kind, each body in every tier, and the self-test
One line a failure, with what to run to see it again:
`FAIL F-Z lung/anaemic in the world 200x: blood 0.412 past 0.400, held in the lung at 312 s  (again: --kind lung --only F-Z --seed 8812)`.
Ladder rules with several conditions are read as a whole; a `med` stop may stand past its exit only at the row's own `cap` (the String's 0.6 and 0.7). `body.*` quantities are read as the rules read them (`body.head_pain`, `body.blood_loss` ...).
All 31 device branches of Dec 23, 12:50 UTC pass it over this branch, on two seeds.
Your row must say the truth: `stops`, `exit`, `med` (`in`, `cap`), `session`, `recovery`; F-L reads them. A deficit (plasma, hb, plt, strain) your code raises and your `med` does not name is a failure too.
CPU time is what is measured: a busy machine fails nothing.

## 5. Injuries at work (the coordinator's item 1; d2-arbour 2)

* **Who raises it**: the framework (`devices._labour`, `_crack`), for every labour kind (`KS.labour(kind, 2)`: a session of kind "shift", or a crowned row: loom, dynamo, stepmill, galley, yoke), in the world and out of it, never a
  kind's own code (the guard puts a break of yours back). Only in a factory hive **with a Mending Arbour that is live, whole, on and lit** (`Devices.mends`): it works its captives as hard as it can mend them. So until the Arbour's row is
  live nobody is ever hurt, and a first hive never knows any of it.
* **How**: no dice. `med["wear"]` 0..1 grows with her labour hours while the machine runs, about 1 in 600 of them on an ordinary shift, sooner spent, thin-boned or wasted (x (0.4 + 2 strain) x (1 + 3 (1 - bone)) x (1 + (0.8 - tone))); where it
  starts is her own (her id). Full, the forearm cracks (the shin of one who walks): closed, nothing bleeds, no hit point lost; pain 0.5 there, strain at least 0.3.
* **The key**: `med["inj"] = {limb part: knit 0..1}` (any part of an arm or a leg; in the world the part's `frac` is True with it). It is in her med record, so `sm["med"]["inj"]` shows it out of the world. `DCR.breaks(med)` -> those that do
  not hold yet, `D.broken(med, n)` the same with her live body. A break she has from elsewhere (a fall, a fight) is taken down at the first look at her in the world (`D.bones`). Wounds are not in it: an open wound is the floor's blood
  (`recovery_for("blood", 2, bleeding=True)`: the Arbour first).
* **Who asks for the place**: the framework: at the crack her session there is over (`lower_end`) and `cantor.ask(H, hive, dev, nid, "failing:injury")` -> an order (in the world) / a move (out of it), why "failing:injury", prio 3, to
  `KS.recovery_for("injury", 2)`: the Arbour, then a cradle; asked again every 30 clock s while she is still at work. No labour kind takes her until it holds: refusal word `"hurt"` (`put`, `put_record`), and her strain
  stays at 0.3 or more while a break is open (`DCR.HURT`), so no gate that asks for a rested body passes her.
* **Who mends it**: the Arbour writes `med["inj"][part]` itself (0.133 a gh) in `tick` and `bg`; there the framework's own knitting stands still (it sets `med["inj_r"] = 0` in a place whose row treats "injury"). Anywhere else the drift
  knits it: 0.03 a gh in a niche or free, 0.045 in a cradle, none in stasis.
* **A wound bound out of sight**: `med["bound"]` = [limb parts], written by the Arbour's `bg`; `D.bones` takes it down the first time she is seen, wherever that is (`dressed` True, `bleed` x 0.2, the key struck). d2-arbour needs 1: done.
* **When it is over**: at `DCR.KNIT_OK` (0.8). It waits there in the record until a body takes it: `D.bones` (once a second in the world) puts `frac` False and strikes the key. A `splint` (items.set_fracture) ends it the same way.
