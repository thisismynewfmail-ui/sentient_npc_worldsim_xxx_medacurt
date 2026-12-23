# d6-lexicon: what this package needs from others

## For everyone
* `logistics.take(hive, "hoard", n)` hands out the OLDEST things, which are the ones already sorted (the Masks' bait), never the front of the unsorted. `economy.stock_of(hive, "hoard")` is always 0, so a chore's `needs: {"hoard": n}` can never be
  met: count with `logistics.stock_items(hive, "hoard")` in the chore's own fn. A chore whose goods ran out meanwhile must return True and close its call, or it stays open for ever.
* In `frame()`, a computed number given to `Quaternion.setFromAxisAngle`, `Vector3.setScalar`, `D._raise` or a small helper of your own is a new heap number (16 bytes a call). Write quaternions and scales in place from a `Float64Array`.
* The devices gallery never calls `initSprites`: every item picture is a blue lump there. My scratch copy calls it after `setReg(...)`; without that no kind that shows items can be judged.

## Suites that turn red for any kind that goes live (none proves a fault of the Well; each was looked into)
1. `tests/test_hollow_kind.py` (wp31r, 7f61f73), 8 lines:
   * U4 `'phrase' never reached anyone`: `SpyMind.tick` (tests/kinds/__init__.py) notes only `evs` and `rt["ev"]`, but `captive_mind._tick` makes the word itself from `ah["phrase_ev"]` / `["tap_ev"]`. Fix: note `ah.get("phrase_ev")`, `ah.get("tap_ev")` too. Proven in my own checks instead.
   * U5 `it makes food / tools / medicine: 0.000`: the row's rates are 0.0 (the stub's own; the things are routed from the hoard, not made). Fix: skip a stock whose rate is 0.0.
   * U5 `fx hollow_where`: `n.d["hollow_where"]` is a record key (the handbook's demos read it too), not an fx. Fix: add it to `FRAMEWORK_FX`.
   * U6 `st.clue (new)`: the panel engine writes `st["clue"]` when a panel of a kind with a lock is opened. Fix: leave `st.clue` out of the comparison.
2. `tests/test_hollow_safety.py` "lexicon: nothing undeclared ... reaches it": the same `st["clue"]`; no act and no free reached the kind. Same fix.
3. `tests/test_hollow_registry.py`: the lines "the 14 v1 kinds", "live_kinds(): the 14" and the like expect no factory kind (the announced correction). 10 of them are red on factory-next without me.
4. `tests/test_hollow_factory_client.py` N-5b counts 40 cases for the v1 kinds; one live holding kind makes 44 (nothing moved, no error). Fix: count over the v1 kinds only.
5. `tests/test_hollow_chores.py` "the hub's fallback ... watched (2 named)": the section takes every live holding kind for one without service rows. Fix: leave out a job the kind's `service` names.
6. `tests/test_hollow_minds2.py` "no factory kind is live yet" (`kits` item U).
7. `tests/test_hollow_people.py`: its Node sandbox does not copy the new `pose_<key>.js` files (`pose_carousel.js` missing). Red on factory-next as well.

## The game
1. **No public way to lift the hoard's unsorted things, or to route one given thing** (`sentient/hollow/logistics.py`). I use the private `_hoard_pop` and `_st(hive)["sorted"]`. Proposed: `lift(hive, n, out)` and `keep_as_bait(hive, item)`.
2. **Nothing reads what the Well learns.** `dev_lexicon.slip_factor(hive, town)` (a Mask's slips x) and `dev_lexicon.noted_slip(hive, town, now)` (whose false word it was) are ready for the town watch (WP-23) to call where a Mask's slip is rolled; a
   lure's willingness should gain 0.1 x lexicon (`alien_actions`). Until then the Masks talk no better and no worse for the Well.
3. **Decay of `study.lexicon`** (0.05 a game day) is done by the Well's own `_fade`. If `kits` adds it centrally, delete `_fade`, or it counts twice.
4. **`stale:lexicon`** lowers EVERY town by 0.08; the design says the last hour of HER town. Asked: an optional town with the effect.
5. The panel's load gauge reads 1.00 "at the limit" for the Well at its ordinary pace, from her first second: `panel_math`'s toll of `hoarse_rate` is full at 0.08. True to the design's table, but it looks like an alarm; a look by the panel's owner is asked.
