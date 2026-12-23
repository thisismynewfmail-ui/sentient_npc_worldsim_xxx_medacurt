# From kitm (all thirty-three together), Dec 23
Found on a trial tree: factory-next edca05b + every wip/d* of 11:52 + fp/kitm, every row live (never pushed). Nothing here was changed by kitm.

1. **A place to rest is asked of the registry, not of the hive** (`alloc.py`, wp22's; `plan.rest_for(k) or plan.holding`, lines 2041, 2163, 2319, 2815 of the trial tree). `rest_for` names the LIVE rest kinds, whether or not this
   hive has one built, working and with a free place. With `shelfward` live and none free, a woman done in a capsule or at the Heart is ordered to a Shelf Ward that is not there, and the fallback `holding` is never tried: she is ordered nowhere.
   Repro: test_hollow_cantor2 `w_capsule_f3` and `w_heart_stops` on a hive without a Shelf Ward, `shelfward` the only factory row live: both red; not live: both green (the suite now runs those two on the first kinds, because what they prove is
   another thing). Every plan has 2 to 6 Shelf Wards, so a player sees it when they are full or broken. Proposal: keep of `rest_for(k)` the kinds with a usable device of this hive; empty -> `holding`.
2. **`kindspec.recovery_for(v, gen=1)` returns kinds of generation 2** (orchard, arbour, somnarium): `field(k, "recovery", gen)` reads the row whichever generation it belongs to. `devices.RECOVERY` is made from it at import, so a v1 hive's
   recovery list grows with the rows. Proposal: `if gen not in SPECS[k]["gen"]: continue`. `crown_order` has the same: in a v1 hive it names stepmill and galley (harmless there, no such device).
3. **The loose of a hive nobody watches** (your READY, "ANSWER to days red"): with every kind live it is the whole of the economy. Fifteen founded hives (3 sizes x 5 doctrines), six game days, nobody near: between day 1 and day 4 every hive has
   its women on the floor, every deck `failed`, every line but nerve, rhythm and temper at 0. See runs/kitm/together.md for the table and for the same hives with the loose put back into a pen after each beat.
4. `dev_*.py` rows: ten kinds' panel tables hold more verbs or effects than their row (carousel, lavage, lung, arbour, stepmill, somnarium, mirrorhands, throatway, ganglion, murmur): `dump()` and the docs made from it miss them unless
   `devices` is imported first (wp31s has the one-line cure for the tool).
