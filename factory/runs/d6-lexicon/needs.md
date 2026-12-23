# d6-lexicon: what this package needs from others

## For everyone
* `logistics.take(hive, "hoard", n)` hands out the OLDEST things, which are the ones already sorted (the Masks' bait), never the front of the unsorted. `economy.stock_of(hive, "hoard")` is always 0, so a chore's `needs: {"hoard": n}` can never be
  met: count with `logistics.stock_items(hive, "hoard")` in the chore's own fn. A chore whose goods ran out meanwhile must return True and close its call, or it stays open for ever.
* In `frame()`, a computed number given to `Quaternion.setFromAxisAngle`, `Vector3.setScalar`, `D._raise` or a small helper of your own is a new heap number (16 bytes a call). Write quaternions and scales in place from a `Float64Array`.
* The devices gallery never calls `initSprites`: every item picture is a blue lump there. My scratch copy calls it after `setReg(...)`; without that no kind that shows items can be judged.

## Suites that turn red for a live kind (base factory-next 46b0af4; none proves a fault of the Well)
1. `tests/test_hollow_safety.py` "lexicon: nothing undeclared ... reaches it": the only difference is `st.clue` ({'plaques': [...]}), written by the panel engine when a panel is first opened; no act, no free, occ the same (printed by a patched copy). Fix: leave `st.clue` out of the comparison, as test_hollow_kind now does.
2. The same suite, "each refusal is counted (('dynamo','unjam',...): 0)": `devices.REFUSED` is bounded at 500 and held 569 keys by then, so the refusal is counted under ('dynamo','...'). One more live kind's junk words fill it. Fix: clear `D.REFUSED` before that section.
3. `tests/test_hollow_chores.py` "the hub's fallback ... watched (3 named)": takes kinds with `service` rows for kinds without. Fix: leave out jobs the kind's `service` names.
4. `tests/test_hollow_minds2.py` "no factory kind is live yet" (kits item U).
5. `tests/test_hollow_controls_fuzz.py --kinds lexicon`: five suite lines (LESSONS 43).
Repaired since my first list: registry, factory_client N-5b, people, test_hollow_kind.

## fp/wp23 (castes), seen in my real-session run on factory-next + fp/wp23
* `sentient/hollow/chores.py:838` `_sort`: `LG.hoard_route(...) > 0` compares a list with an int: TypeError at the first `sort` chore, every time. Fix: `return bool(LG.hoard_route(...))`.
* founding a factory hive gives no `eco` on this base; I call init_eco by hand in the check.

## The game
1. **No public way to lift the hoard's unsorted things, or to route one given thing** (`sentient/hollow/logistics.py`). I use the private `_hoard_pop` and `_st(hive)["sorted"]`. Proposed: `lift(hive, n, out)` and `keep_as_bait(hive, item)`.
2. **Nothing reads what the Well learns.** `dev_lexicon.slip_factor(hive, town)` (a Mask's slips x) and `dev_lexicon.noted_slip(hive, town, now)` (whose false word it was) are ready for the town watch (WP-23) to call where a Mask's slip is rolled; a
   lure's willingness should gain 0.1 x lexicon (`alien_actions`). Until then the Masks talk no better and no worse for the Well.
3. **Decay of `study.lexicon`** (0.05 a game day) is done by the Well's own `_fade`. If `kits` adds it centrally, delete `_fade`, or it counts twice.
4. **`stale:lexicon`** lowers EVERY town by 0.08; the design says the last hour of HER town. Asked: an optional town with the effect.
5. The panel's load gauge reads 1.00 "at the limit" for the Well at its ordinary pace, from her first second: `panel_math`'s toll of `hoarse_rate` is full at 0.08. True to the design's table, but it looks like an alarm; a look by the panel's owner is asked.
