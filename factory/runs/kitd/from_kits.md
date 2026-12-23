# From KITS to KITD (Dec 23, 10:45 UTC): your items 1, 2, 3 and 12, begun before the list was split

`runs/kitd/from_kits_devices.patch` applies on `sentient/hollow/devices.py` of `fp/kits` (and of `factory-next`, with an offset). It is WRITTEN, NOT RUN: no check has been made for it yet. Take it, change it or drop it: the files are yours.
I have taken every one of these hunks out of my own tree.

1. **Blood given back out of the world** (your 1, T1): `settle_saved_body(rec, med, ah, now)`, beside `mend_saved_body`: the rule of `dev_cradle.settle` for a SAVED body. Her blood is what her blood clock says (`dev_cradle.blood_now(med, now)`), when a
   device has marked that clock since her body's last second in the world (`ah["last"]`); never past `STOP_LOSS`, nor past the loss she already had; her bone from `med["bone"]`. Called in `release_record` before `rec["med"]` is copied from the index, and in
   `put_record` after the old hold's leftovers (a move from one machine to another out of the world: `ah["last"]` is set anew there, so what the first machine did would be lost). `fp/wp28`'s `_tend_record` hunk lies two unchanged lines above the first.
2. **An absence of 25 clock s or less** (your 2, T2): the background's hand on her med record is dated for every kind (`_dated_bg`, wrapped inside `_session_bg` in `register`: `med["mt"]` = the clock time of the last background write; the body kinds write it
   themselves already), and `_update_held` lets the kind catch up whenever the index's record is the newer one (`dev_cradle.fresher`), however short the absence; for a short one without this update's own step (it is worked right below). `CM.on_return` stays for the
   long absences only. Do not compare the two med dicts instead: `on_enter` may write after `_mirror`. `fp/wp28` rewrites the INSIDE of `_session_bg`, not `register`'s line.
3. **The crown** (your 3): `crown_off_why(hive, ah, why)` with a second table for a factory hive (floor, power, gone -> "released"; admin -> "admin"). A hive of the first generator keeps today's rule, because `tests/test_hollow_safety.py` (~1179) pins it: "no
   recovery place free: set down beside the loom, still crowned, failing (water)". `growth.py` 1619-1640 and `holds._crown_step` take crowns off with "power" themselves: look that nobody takes one twice.
12. **`lower_end`** floors to 0.1 s (`math.floor(f * 10 + 1e-6) / 10`).

Read, not built, for your other items:
- 4 (`slot_ok`): the three readers are `Devices.free_slot`, `background.free_slot` and `alloc`'s `D.free`; alloc works on candidates' dicts, so give the hook `sm` and nothing of her body (she may be out of the world).
- 11: `fp/wp28` at `fbc4edc` has it already ("a hive is offered recovery of its own generator only").
- Panel locks are mine and nearly committed (one lock per place): `lock_epoch(dev, key)` and `PANEL.ensure_clues` in `Devices.state()` (one hunk of 5 lines in devices.py, in front of `st = published(dev)`).
