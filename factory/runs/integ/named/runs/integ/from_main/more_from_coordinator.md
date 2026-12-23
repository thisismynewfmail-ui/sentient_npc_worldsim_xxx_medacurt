# More for `integ` from the coordinator (Dec 23, 08:59 UTC): the rest of the light suites on factory-next f43b66c

All 23 light suites have now run on the preview with 4+ other suites beside them (load average 14). Beyond what your brief lists:

* `test_hollow_cantor2`: 3 FAILs, **all timings**: A12 "a decision at 60 candidates x 47 kinds" 4.49 ms and 4.32 ms against 3.0 ms, and "the pure sections run in under 3 s" 8.31 s.
  (log `runs/next/logs/085357_11761_test_hollow_cantor2.log`). Measure it once in a pinned lane (`hrun integ timed ...`) before you change anything: it is most
  probably the load only. If it is over budget alone too, find what got slower between fp/wp22's own head and the preview.
* `test_hollow_panel_math`: 1 FAIL, "the suite ran in 8.6 s (< 5 s)": the same question.
* `test_hollow_economy`: "ran in 3.45 s (< 3 s)": the same question.
* PASS: logistics, registry, words, hive_v1_pin, compat, devices, panel, safety, lines, panel_client, framework2, saves, work_devices, captive_mind, econz, tools.

A rule for every wall-clock bound in a suite that will be run beside others: it measures CPU time (`time.process_time()` or a per-call best of
several rounds), or it is taken in a `timed` lane; it never fails because the machine is busy. Do not simply raise a bound to hide a real slowdown.
