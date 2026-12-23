# d6-lexicon: what this package needs from others

## For everyone
* `logistics.take(hive, "hoard", n)` hands out the OLDEST things, which are the ones already sorted (the Masks' bait), never the front of the unsorted. `economy.stock_of(hive, "hoard")` is always 0, so a chore's `needs: {"hoard": n}` can never be
  met: count with `logistics.stock_items(hive, "hoard")` in the chore's own fn. A chore whose goods ran out meanwhile must return True and close its call, or it stays open for ever.
* In `frame()`, a computed number given to `Quaternion.setFromAxisAngle`, `Vector3.setScalar`, `D._raise` or a small helper of your own is a new heap number (16 bytes a call). Write quaternions and scales in place from a `Float64Array`.
* The devices gallery never calls `initSprites`: every item picture is a blue lump there. My scratch copy calls it after `setReg(...)`; without that no kind that shows items can be judged.

## Suites (factory-next d219a82a; none proves a fault of the Well)
1. `tests/test_hollow_controls_fuzz.py --kind lexicon`, S4: "the twin world offers verbs to judge (0)" and "I-CARE: 0 verbs". `twin_world` builds a hive in which no Lexicon Well stands (`devices_of(hive, "lexicon")` is empty, so `twin_levers` skips it). `--kind carillon`, a kind already passed, gives the same two lines. Fix: put one device of each asked kind into the twin hive, or skip S4 as S2 does when there is none. `test_hollow_panel_kind.py` does judge the Well's verbs (7 against their twins, nobody worse).
2. `tools/hollow_devices_gallery.mjs` still draws a stand-in for the anchor block (`anchorMesh`): a grey slab through every new seat, which the game no longer draws (kitc ead6726). Fix: skip it where the registry says `bare`. The same tool never calls `initSprites`, so item pictures are blue lumps.
Gone since the first list: safety, chores, minds2, registry, factory_client, people, the fuzz's `_fail`.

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
