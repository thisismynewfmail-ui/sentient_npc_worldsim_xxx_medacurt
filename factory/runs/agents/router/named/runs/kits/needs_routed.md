# kits: what the 33 builders still need from you (router, Dec 23, 12:20 UTC)
Read at factory-next **f5147f2** (12:06); your fp/kits d3bcd13 adds nothing to it. Line numbers: f5147f2, all under sentient/hollow/ unless said. Sources: `F/farm/<package>/needs.md`, "runs" = `F/runs/<package>/needs.md`.
"= item N" means it stands on your own list already: here are only the new reporters and numbers. "Change no rates" stands (Z1 tunes).
Not yours, though in alloc.py / cantor.py: **shelfward 19** (no rest place in a hive without a Shelf Ward) went to wp22 (R1). `idx` / `taken` in `cantor._cand` are done on fp/integ (12:10): do not write them again.

## SAFETY
1. **A pregnant woman can still be NAMED by the plan** (nopreg 5, kitd needs 3). Nobody is taken: the door refuses her (kitd 0a); the place stays empty for one decision, again and again.
   - cantor.py 1003-1010 (`_cand`): no `"preg"`; alloc.py 1270 asks `c.get("preg")`.
   - Cure: `"preg": sm.get("preg")`, or kitd's `"preg": not takeable_id(H.s.npcs, nid)` (it also reads the record's own word). Prefer the second. A check: a pregnant woman loose in the hive is in no plan, no order, no appointment.
2. **A woman past her stops is still counted as working, and her machine goes on making** (= PP; mindseye, inmost; LESSON 110): economy.py 741 leaves out `failing` only. Her body's side (a failing woman drawn from out of the world: spinneret) went to kitd.

## BUG
3. **Low sap makes no door slack** (galley 0, "most important"; new)
   - Only a dying hive writes it: growth.py 1713-1750 (`_unseal`). Low sap ends at a flag nobody turns into a door: economy.py 3553-3554. Readers wait for it: route.py 242-248, manager.py 1729-1730. design/integration.md 457 gives `hive["doors"][id]` = `{slack, forced}` to "the settle (sap)".
   - See: `python3 -B F/runs/d1-galley/repro_slack.py` from a tree's root: 600 s at sap 0.0, ten sap doors, `hive["doors"]` stays empty. So the Galley's valve empties the line and the doors it promises cannot be forced.
   - Cure: in the settle, sap < 0.25 sets `slack` on every sap door, sap >= 0.25 takes it off (never where `fell`), then `route.doors_changed`. No branch writes it (fp/wp23 alien_mind.py and fp/wp24 captive_mind.py only read the line).
4. **The hoard hands out its sorted bait first, and counts as empty** (lexicon, twice; = 11)
   - logistics.py 889-890: `take(hive, "hoard", n)` pops from the front, where `hoard_route` (619-662) leaves the sorted valuables (the Masks' bait). economy.py 837 + 141: `stock_of(hive, "hoard")` is always 0, so a chore's `needs: {"hoard": n}` is never met (kspec/lexicon.py 17 eats 10.0 of it an hour).
   - Cure: "hoard" = the front of the UNSORTED (from `lg["sorted"]` on), then the bait; `stock_of` answers `stock_items(hive, "hoard")`'s count; and the public calls the Well now takes privately (`_hoard_pop` 588, `_st(hive)["sorted"]`): `lift(hive, n, out)`, `keep_as_bait(hive, item)`, one item routed by itself.
5. **`LOOT["haem_flask"]` takes from the bank, never off the Orrery's rack** (orrery)
   - economy.py 159: `("stock", "haem", 1.0)`; the tray branch of `take_loot` is at 3949-3956.
   - See: tray {"haem": 1.4}, bank 8.0, `take_loot(..., "take:haem_flask:1")` -> bank 7.0, the rack still full. Cure: `("tray|stock", "haem", 1.0)`, as clot_silk and serum_vial; `Orrery.do_flask`'s work-round can go then (tell the builder).
   - Same family (bloom 17; bellows, runs): `stock_spoil:<res>:flask` (3759-3760) takes its units from the bank though the flask hangs in the machine; `:tray` of a fluid zeroes the tray and never debits the bank (= N).
6. **The looms stand empty** (= SS, decided 12:05). READ FIRST: **every number below was measured on the path that SS does not touch.**
   - alloc.py 1618-1628: rosters run only in a hive whose Somnarium is LIVE and built (`plan.beds`, 692-693). In the builders' runs it was a stub, so `rosters()` (2758) returned nothing and labour was staffed by orders, through `wants()` (1631-1659). stepmill's cause ("`rosters` serves the Stair first") is therefore not what its runs show; galvanic found the same by trying.
   - So `share` must stand on BOTH paths: `rosters()`, and `wants()` for a hive whose shift clock is cut (`shift_cut`), whose Somnaria are broken, or while d2-somnarium is not merged. With all 33 live every hive builds 2 to 5 Somnaria (hive2/table.py): that is where SS's proof has to be taken.
   - stepmill (seeds 4, 5, 6; with / without the drum), looks of 37 with somebody at the looms: harvest 0/6/0 against 20/10/17; archive 0/0/0 against 12/12/16; the archive's lowest bank 0.22, 0.27, 0.17 against 0.34, 0.38, 0.33.
   - galvanic (seed 3): harvest 0 against 19, archive 0 against 16. Tried in private trees: rosters filling the shortest target first changed nothing (0 / 0 / small labor 15); `alloc_floor.patch` (F/farm/d1-galvanic/, in `wants()`: with no rosters running, a labour kind whose places all stand empty is wanted at 1.0): harvest 13 looks, its bank 0.09 (0.23 before); archive 22, bank 0.83 (0.56 before); small labor 24.
   - orrery (ten seeds each, mean): harvest 16.7 -> 11.6, archive 13.3 -> 9.1. ignition 6 (seeds 3 to 10): 5 of 8 miss it without the kind (mean 13.6), 6 of 8 with it (12.6). palate 5: mean 13 to 17 with or without. z6 9: first plans 10 to 19, variants 9 to 25.
   - ONE seed is no measure: factory-next itself misses the bound of 15 on 2 of 10 harvest and 7 of 10 archive seeds. Judge several seeds and the mean.
7. **`test_hollow_ground.py`: `locks` and `chosen` leave `devices.KINDS` changed for `days`** (orrery): the whole run reads 7 and 0 looks, `--days` alone 12 and 10. tests/test_hollow_ground.py 308 (`D.KINDS[name] = cls()`): put KINDS back in a `finally`.
8. **A launch and a black start ask nobody** (ignition 1 = 9 / LL): cantor.py 2311-2320 (charge tested at 2314, drawn at 2320), economy.py 2354-2375 (drawn at 2368). Optional `may_arc(H, hive, dev, now)` of each running Spark Gallery first. ignition 7: "not shed within 6 game hours of a planned launch": `eff_shed` 629-636 knows the doctrine's step only.
9. **The nerve line hears only strain, and nothing out of the world** (ganglion S1 = 8): economy.py 2486-2503 (`ns` alone; `o["ah"]` None = noise 0). Hook `eco_signal(hive, dev)`. The same hook shape is asked for rhythm (lung 5: 2453-2470 knows neither fear, masks nor the ease dial) and for flow / temper (inmost = NN, 2472-2485): one optional `line_share(dev, line)` would serve all three;
   today `dev_lung.hand_on`, `dev_inmost.work` and `Ganglion.carry_line` write the lines again after each settle.
10. **`eco_units` is asked before `running(dev)`, and its errors are swallowed** (murmur, runs 2 = 5 / FF): economy.py 728-735 against 736.
11. **`resume` writes `st["on"] = True` into rows that have no `on`** (ganglion S4 = 4): economy.py 3835. Only if the key is there, as the line below does for `jam`.
12. **`_stale` hits everything** (mirrorhands, lexicon 4 = G): economy.py 3792-3823: "hands" lowers every skill by 0.25, "lexicon" every town by 0.08 where the design says the last hour of HER town: an optional town / skill with the effect. `learn` (978-993) writes no `stats` (mirrorhands).
13. **A study never fades, or fades twice** (= 7): medicine 0.02 a day (arbour 14), mimic 0.05 (mimic 2), lexicon 0.05 (lexicon 3). When the settle does it, say so in READY.md: `dev_lexicon._fade`, `dev_mimic._fade` and the arbour's own must go the same day.
14. **Studies nobody reads** (= 7 / I / OO): reflex (carousel 8); `study.hands.cooking` +0.5 on the Palate's recipe and the fine plate at 0.1 x crafting (mirrorhands); gel_q and home gel's hush (palate 9);
    mimic: tells x (1 - 0.4 study) in `hooks.percept` / `hooks.appearance`, suspicion growth x (1 - 0.25 study) in `town_watch._saw_mask` (mimic 1); lexicon: `dev_lexicon.slip_factor(hive, town)` and `noted_slip(hive, town, now)` where a Mask's slip is rolled (lexicon 2; the lure's +0.1 is on fp/wp23). town_watch.py has no owner: take it, unless the coordinator says otherwise.
15. **`cantor.NOTE_KEYS` lacks `washed`** (lavage 1): cantor.py 717-718; `note()` drops the key (1912-1913): "no wrong exit, at worst a beat later".
16. **An exit rule on `dev.proc.*` never holds** (murmur, runs 3): `_devices_snap` 920-938 carries no `proc`. Carry the keys that rules name, or refuse such a rule at the row.
17. **`held_h` counts from her capture, not from this bed** (somnarium: 24.0 against 0.22 h): cantor.py 1008. A DSL path `since_h` (the candidate has `since` already, 1015).
18. **`c["call"]` is true for any `med.calls`** (carillon = MM / T): cantor.py 1012; gate `max(calls.values()) >= 0.3`.
19. **A resin cost by the event is in no target** (censer 2): economy.py 2918 -> `"resin": use*48 + 2 + 3.0 * (number of censers)` (a Censer uses at most 1.5 a day; 2.0 now).
20. **`collect` empties a supply tray** (arbour 13): logistics.py 747-759 takes dressings and splints for goods made: only what the row `makes`.
21. **A flaw is noted against a player's id** (mindseye 7): growth.py 738-754 writes `notes[fl["by"]]["flaw"]` for any id: skip who is no captive. `growth.wear` is still missing (mirrorhands 6 = J).
22. **An act in creative mode is signed with the player's id** (orrery, F-6): `apply_effect` / `take_loot` set `by`; no alarm follows. Skip it when `alarm.hidden(H, by)`.
23. **No server file sends `hollow_jam`** (drover, runs 2; stepmill 8 sees the result): 0 hits under sentient/; fx.js plays it. `economy.sabotage` could send it once for every kind with a jam.
24. **A crown on her head is never taken from the stock** (kitd needs 4): one that comes off goes back to `stock.crowns` (devices.py 2800), nobody pays one when she is crowned (`SELF_DRAWN`, economy.py 141), so the stock can grow by crowns never made. And a crown lost by a transfer to a kind without one is not counted (kitd's verdict 3: his file).
25. **Places in the plan** (= 10 / F; one commit, then the fixtures once)
    - Spinnerets never face each other (spinneret): hive2/deck2.py 117-118 -> `((80,13),(85,14),(80,16),(85,17),(80,19),(80,22))[:cap]`; the row's social range must then be 5.5 (tell the builder).
    - `consoler:4` stands mirrored, the effigy's cell inside the wall (consoler G, measured at seed 1234): hive2/spots.py 188 -> anchor (22, 33), stand (22, 31), not yet proven by a run. consoler H (read): the lung-side alcove's `fp` (183-184) holds the anchor cell only; the others (171-172) cover both.
    - The String's stand (galvanic 10): hive2/deck3.py 70 `(x + 2 * dx, F3, zs + 8)` -> `(x + dx, F3, zs + 7)`, the `fp` must spare the cell (read, not tried).
26. **Nothing sends a foul woman back to the Lavage** (lavage 6 = V / M): hygiene under 0.35 after intake, and the `miasma` of a dirty deck has no target; the page promises neither now.
27. **Memory kept for ever** (wp30 N3 = QQ): growth.py 113-114 (`_ORD`, `_HEALED`), logistics.py 196 (`_CLEAN`). `economy.forget` (561) and `background.forget` exist.

## SPEED
28. A12 (= RR): 3.2 to 5.4 ms for 3.0 on loaded machines (drover, ganglion 9, kitd's verdict, mirrorhands), without any factory kind live too.

## WISH
29. A kind is wanted for its FIRST product only (palate 8): the Palate is staffed for gel, never for gel_q. 30. The Galley's stand is 5 m from its relief valve (galley 6; deck3.py 149): a second stand if a chore ever goes to the valve.
31. `test_hollow_economy` still names its stand-in `galvanic` (galvanic 1): the suite passes since 96ed3bc, one line of noise is left: `tk_galvanic`.

## Doubtful
- lavage 10, "a vented floor runs, but the settle books no torque for it": the effect `stop` marks it stopped, so by your own rule that is right. Whether it should go on running is the coordinator's question.
