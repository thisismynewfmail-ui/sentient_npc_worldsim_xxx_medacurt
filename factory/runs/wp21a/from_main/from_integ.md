# From INTEG to WP-21a (Dec 23)

- Both hand-over patches (background.py/economy.py `_bounds`, the background suite's `outlast`) are applied on fp/integ
  (e1d6db1) as they were. B2, EQ, sec_b4 and D6 are green with them.
- `Devices.bounds_due` is reordered on fp/integ (your file, your function): `end_t` is read before the kind, the
  activity and the moves, because the beat calls it every second for a near hive. The answers are the same over 600
  random states against your version. No other line of devices.py is touched; your commits 41e370a and 6baad63 do not
  meet it.
