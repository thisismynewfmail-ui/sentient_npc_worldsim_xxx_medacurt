# WP-28 the floor, recovery, med v2: the interface (for WP-23, WP-29, WP-30 / wp30b, D1.6 throatway, kits, wp31r, every device package)

Branch `fp/wp28` (local; its GitHub copy is `wip/wp28-b2`). `D` = `sentient.hollow.devices`, `KS` = `kindspec`, `DCR` = `dev_cradle`,
`H.devices` = the live `Devices`. Clock seconds everywhere; 50 = a game hour (gh), 1200 = a game day.
State 10:20 UTC Dec 23: sections 1-4 are written and stable (names, shapes, rules), being tested; section 5 (injuries) is what I build next: its names are fixed.

## 1. The `tended` record (audit D1(a)): the floor stays on a woman it let out

`n.d["tended"]` in the world, `sm["tended"]` (the index entry) at every tier; read it with `D.tended(H, who)` (an NPC, an id or a record) -> the dict or None.

    {"v": the vital she was let out on ("blood" "water" "food" "air" "cold" "heat") or None (power failed / her session's bound: her body was well),
     "why": how she came out: "floor" | "power" | "bound", or any other way out while her body was failing ("freed" "rescued" "gone" "escape"),
     "t": clock time, "hive": id, "dev": device id, "kind": its kind,
     "to": the recovery device a Keeper was last sent to take her to (id) or None, "ot": clock time the hive was last asked}

* **What it is not**: no hold, no procedure, no lock. She may get up and walk; anyone may lead her away. `n.d["ahold"]` is gone, `taken.stage` is "loose".
* **What it does** (the framework, `Devices.step` after every step of her body; nobody else has to do anything): no vital past its hard mark (or past what it was when she was let out), no step
  that could reach a lethal line, the wounds she came out with bound and held; inside the hive's walls her core eased into the halls' band, hunger and thirst eased under 0.45. Wounds
  somebody else gives her afterwards are theirs and bleed as any wound does.
* **It stays on her while she is led, slung, called, and while she rides a passage kind (Maw, Throatway capsule)**: do not clear it, do not re-make it. A passage kind may hold her although she fails.
* **It ends by itself**: in a recovery device; in any other device, a pen or a stand once her body is clear; when she is no longer the hive's (escaped, freed out of reach); at her death.
* **The hive is asked by the framework**: while her body is failing (and she came out by "floor", "power", "bound" or "gone") an order for a Keeper stands in `hive["orders"]`:
  `{"id": nid, "to": <recovery device id>, "why": "failing", "t": now, "prio": 3}` - her own deck first, then the kinds in ECONOMY 8.2's order for that vital, then the nearest; two let-out women never
  get the same last place. It is renewed (only its `t`) every 30 clock s while its device can still take her or a Keeper has claimed it (`by`, `bt` < 90 s); never dropped from under a Keeper;
  made again when its device was filled, broken or went dark. None free: no order, asked again every 30 s, and she stays tended. The Cantor's own orders for the floor read `why: "failing:<vital>"`:
  test with `str(o["why"]).startswith("failing")`.
* Nobody holds her (freed, rescued, escaped) but her body is failing: the guard stands, no order.
* **Out of the world** (nobody sees it) she is moved to the best free recovery device at once (`put_record`), else asked again every 30 s.
* **For WP-23**: never a recapture of a tended woman (`HollowSubdue`, a lash, a crown): fetch her by the order (lead or sling). `C.reserve_keeper` / the capsule: nothing of mine to call. **For wp30b (audit D1(b))**: outranking and
  crossing decks is yours and WP-23's; the order above is the one to serve. The guard needs `H.inside(hive, pos, pad)` (the manager has it) and `Devices.step(dt)` once a tick (as today).

## 2. Letting out and recovery

* `Devices._let_out`: moved on at once (`transfer`) only to a free recovery device **on her deck within 24 m** (`D.LET_OUT_R`) that treats the failing vital; else set down beside the device (`release(n, "floor")`) + section 1.
  All of the floor's releases go through `Devices.release` / `release_record` with why "floor" ("power", "bound"): so through `CROWN_OFF_WITH`, `give_back`, `on_free`.
* `Devices.recovery_places(hive, vital=None, nid=None, frm=None, near=None, body=None)` -> free device records, best first (frm: the device she is in, or a position). Skips broken, switched off, dark decks, a berth without power.
* `KS.recovery_for(need, gen, bleeding=False)`: ECONOMY 8.2's order; `need="vital"`: kinds that treat any vital of the floor (never the Somnarium). A kind appears as soon as its row is `live` with a `recovery` field; a gen-1 hive only gets kinds of gen 1.
* A recovery kind's row: `recovery={"treats": (...needs of KS.NEEDS...), "prio": n, "rates": {med field: per gh}}`. Its own `tick`/`bg` applies the rates: `DCR.drift(med, hours, rates)` with per-game-day rates.

## 3. Med v2 (`dev_cradle.drift`): what is moved for you, and what you must not move

* `DCR.OUT` / `OUT_BODY` per game day (a kind with `med_drift = False` gets it from the beat, held or not; with `med_drift = True` you call `DCR.drift(med, hours, DCR.OUT_BODY)` in the world, `DCR.OUT` out of it):
  plasma -0.25, strain -0.2, hoarse -0.2, hush -0.35, calls -0.35 each, hb -0.06, plt -0.25, tone (below), titre (below), bone +0.05 (out of the world).
* **tone**: starts at 0.8 in a factory hive; the framework writes `med["tone_r"]` (its rate a game day where she is held, `KS.tone_day(kind)`: 0 in stasis or when your row's `med` names `tone`, your `recovery.rates.tone` x 24, -0.02 for
  crowned / walking / working kinds, -0.1 for the others) and takes it off when she leaves. You never write `tone_r`; you may raise `tone` (the Drover).
* **titre**: a kind writes only `med["dose"] = {"n", "t", "peak", "press", "bar"}` (and may keep its dose times in `dose["ts"]`): see 3.1.
* **hush, calls**: gone within three days of her release (0.95 / 0.35). `calls` = {pattern: 0..1}, raised by you, at most 1.0.
* **draw_t** is stamped by the framework on every step in which a draw kind's (`KS.draw_kinds()`: a row whose `med` raises plasma, hb or plt) procedure raised one of the three - in the world and out of it. You write nothing. `put` and
  `put_record` refuse a draw kind within 24 gh of her last draw of any machine: refusal word `"drawn today"`.
* Deficits in the body, wherever she is (framework): energy at most 1 - 0.6 hb (hb counted to 0.25), her wounds bleed x (1 + plt) (plt to 0.35), never past the floor's clear mark.
* Free again, everything fades in closed form (`DCR.fade`, `med["ft"]`); taken again it is closed at that moment (`DCR.retaken`). Nothing for you to do.

### 3.1 titre and the Thorn (answer to d4-thorn's needs)
`panel_math.thorn_titre(dose times, now)` is the curve. The drift follows the same curve by the days her body lived since `dose.t` (so a woman carried off by a player, or a hive that stood still, stays right) and equals it for every course.
While `dose["ts"]` is set and her hive stands the drift leaves `titre` alone: the Thorn's `work()` writes it.  (being built now)

## 4. `tests/test_hollow_floor2.py`: every device package's floor gate

    python3 -B tests/test_hollow_floor2.py --kind <key>      the gate for one kind, live or not (a stub's row is run as if live)
    ... --seed <n>                                           the women and dice of a failed run again (also FUZZ_SEED=<n>)
    ... (no argument)                                        the suite: the 14 first kinds, a rotating seed, under 120 s of CPU
    ... --full                                               nightly: every live kind at full size
One line a failure: `FAIL F-Z lung/anaemic 200x: blood 0.412 past 0.400 held in the lung at 312 s (again: --kind lung --seed 8812)`.
Your row must say the truth: `stops`, `exit`, `med` (`in`, `cap`), `session`, `recovery`; F-L reads them.

## 5. Injuries at work (the coordinator's item 1 of 09:58; d2-arbour 2)

* **Who raises it**: the framework, for every labour kind (session kind "shift", or a crowned row), in a factory hive, in the world and out of it, never a kind's own code (a kind's hooks may still never wound: the guard puts it back).
  Not dice: wear. `med["wear"]` 0..1 grows with her labour hours, about 1 in 600 of them, faster with strain, tiredness, leached bone and low tone; at 1.0 the bone of a forearm or a shin gives (a clean break: no gore, no loss, healing whole).
* **The key**: `med["inj"] = {part: knit 0..1}` (parts `l_forearm r_forearm l_shin r_shin`; in the world the same part has `frac` True). It is in her med record, so `sm["med"]["inj"]` shows it out of the world. Any break or open wound a
  captive has from elsewhere (a fall, a fight) in the world is written there too, by the framework, once a second.
* **Who asks for the place**: the framework: `cantor.ask(H, hive, dev, nid, "failing:injury")` -> an order / a background move with why "failing:injury", prio 3, to the first free of `KS.recovery_for("injury", 2)` (the Arbour, then a cradle).
  A labour kind refuses her meanwhile (refusal word `"hurt"`).
* **Who mends it**: the Arbour raises `med["inj"][part]` by its own rate (0.133 a gh) in `tick` and `bg`; anywhere else at rest it knits at 0.03 a gh (the framework). At 0.8 the framework ends it: the key is gone, `frac` False, the part whole again.
  So the Arbour needs no record read out of the world, and nothing is lost when a hive has none.
