# needs.md - WP-D3.6 drover

## For everyone
- `devices.lower_end` rounds the time to 0.1 s, sometimes UP: a care dial that calls it with the projected finish makes held_s rise by up to 0.05 s and the panel's monitor undoes the act (MONOTONE). Pass
  `math.floor(t * 10) / 10`. Proposed fix in devices.py lower_end: floor instead of round.
- `Kind.vals` runs once a place for the slot map: with six places a rich table goes over the 0.3 ms pass. A dict subclass whose get() works a value out when it is read keeps it cheap (dev_drover.Vals).
- `selection_fields.json` (out/wp31s) is not on the helper machines: gen_stubs.py cannot run there.

## For the coordinator
- panel gate, "browser": `[(<align lock's verb>, 0, 'not offered')]` for every kind with an on-slot align lock, the handbook's demo too: the browser draws the lock usable at an EMPTY place while the server refuses it.
- integration's entry rule `body.energy >= 0.4` is a body.* clause: always False out of the world, so a far hive's Cantor never chooses the Ring for anyone (first builder's finding).
- The per-kind gate cannot prove a `free` that needs lock and pin first (it skips verbs already seen): proven by I-PREFIX and tests/kinds/drover.py.
