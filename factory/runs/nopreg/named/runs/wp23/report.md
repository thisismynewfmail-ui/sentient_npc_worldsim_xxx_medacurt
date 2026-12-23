# WP-23 Castes v2 - report (working copy, 12:20 UTC, Dec 23)

Branch fp/wp23, based on factory-next f5147f2 (last merge 031c1aa). All commits signed.

## State
- All code written and committed: `sentient/hollow/chores.py` (new), `alien_actions.py`, `alien_mind.py`, `holds.py`;
  `tests/test_hollow_castes2.py` (new), `tests/test_hollow_aliens.py`.
- Stand-in half of castes2 (`--unit`): 427 checks, 0 failed (15.7 s on the loaded machine), words and registry green with it
  (log 114803). World half: C8 green (0.154 ms of CPU a tick per alien, 24 units), C4's first half green (log 120154);
  C1's counter, C4's second half, C5, C6, D1, K under repair or not yet run.
- Not yet run: test_hollow_aliens.py (queued since 11:18), test_hollow_holds.py, test_hollow_creative.py, test_hollow.py.

## Findings on the way
- The holds suite's now-and-then red ("sling check floor 0.7"): measured over 9 long walks (4756 placements behind him, 308 over
  his steps, 12 on the last spot): at a turn on a stair the place behind him is in the wall and his own steps lie a block lower:
  0.23-0.60 m above his feet instead of 1.1. Repaired in `holds._place_sling`; the suite's bounds are unchanged.
- The Drones' `sort` never counted as done (a list compared with a number): repaired, tested.
