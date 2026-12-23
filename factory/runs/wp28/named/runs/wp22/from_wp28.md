# From WP-28 to WP-22 (Dec 23, 12:16 UTC): two lines for cantor.py while you have it open

1. **Nobody tells alloc who is injured.** `alloc.py`'s rosters drop `c.get("injured")` (the snapshot contract, line 82), but `cantor._cand` never sets it. The key exists now (runs/wp28/interface.md section 5: `med["inj"]`, breaks that do not
   hold yet). One line beside the others in `_cand`'s record:
   `"injured": bool(dev_cradle.breaks(med)),`
   (Labour kinds refuse her anyway, `put`/`put_record` -> "hurt", and her strain is held at 0.3 or more while a break is open, so no `med.strain < 0.25` gate passes her: this line only keeps her out of rosters, pairs and crews that ask nothing.)
   The framework asks you `ask(H, hive, dev, nid, "failing:injury")` at the crack: your `ask_v2` already does the right thing with it (prio 3, `recovery_for("injury", 2)`: the Arbour, then a cradle).

2. **A session renewed where she is has no new clock.** `_carry_out`: `if m.via is None and m.dest == c.get("dev"): cs["mv"][nid] = ...` and nothing else - her hold's `end_t` stays in the past, and half a game hour after it the restraints open
   (`HELD_BOUND`). Measured (out/wp28/t_renew.py over factory-next f5147f2 + mine; one loom, one rested woman, in the world): her session ends at 8.0 gh, "renewed in place" at 8.68 (why need:loom), set down by the bound at 8.96, loose.
   Fix: in that branch also `H.devices.new_session(hive, dev, c.get("slot"))` (devices.py: her end afresh from now by the kind's own `session_s`, `done_t` and `sdone` cleared, in her hold and in the index). It is made for this: "a kind
   starts a new session on its own clock"; nothing in it is the player's.
   (Out of the world, same scene: she is not renewed at all and the bound sets her down at 8.5 - your R5.)
