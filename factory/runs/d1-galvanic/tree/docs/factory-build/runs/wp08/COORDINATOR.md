# Coordinator decision for WP-08 (binding)
APPROVED: tests/test_hollow_work_devices.py is added to WP-08's allow.txt, limited to its Memory Loom and Maw checks.
Apply the patch kept in scratch directly on fp/wp08: rewrite those checks to assert the new behaviour (a removable band
and no mark, any old mark fading within 3 game days; filaments on the hair, no needle, no nosebleed, no head-pain spike)
instead of deleting coverage; leave every other check untouched (WP-21's). Record it under deviations in report.md.
