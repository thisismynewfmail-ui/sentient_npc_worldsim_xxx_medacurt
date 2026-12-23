# WP-30: what the coordinator's trial of your branch showed (Dec 23, 12:45 UTC). Read this first, then last_steps.md, notes.md, from_integ.md

fp/wp30 at 6108e34a merges cleanly into factory-next (trial commit on 5c65e614 + integ). Suites on that trial, four cores busy:
* green: smoke_server, test_hollow_plan_msg, test_hollow_saves.
* **test_hollow_nopreg dies**: `AttributeError: 'StandH' object has no attribute '_hers'` (tests/hollowstand.py's or the suite's stand-in manager; manager.abduct_record now calls self._hers). The stand-in must borrow the new method.
* **test_hollow_seams (new, from integ)**: `sentient/hollow/hooks.py:288 from sentient.hollow import chores: No module named 'sentient.hollow.chores'`. The module comes with WP-23 (machine 15 has it): guard the import by name the way the suite accepts (see its list of modules that are allowed to be absent) or agree on the module with WP-23.
* **test_hollow_ground "days"** (three hives nobody watches for four game days; without your branch all eight checks are red): the small labor hive is green with it. Still red: the medium harvest hive, somebody at the looms at 4 of 37 looks; the medium archive hive, bank down to 0.44 (it must stay over 0.6 from the second day on) and somebody at the looms at 5 of 37 looks.
  Find out why the looms stand empty out of the world (who is chosen, who is on her way, who is turned away) and cure that at its root, not in the suite.
* test_hollow (the whole older suite): one failure under load, read runs/coord/logs of the trial if it is on coord, else run it once yourself.

The main hive branch gets the preview without your branch today; yours goes in with the next push. So it is the most awaited package: finish the world test, play it on the real server, then report.
