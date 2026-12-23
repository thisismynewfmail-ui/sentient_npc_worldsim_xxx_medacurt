p = "/tmp/claude-0/s/700943689241/scratchpad/factory/runs/devkit/04_mind.md"
s = open(p, encoding="utf-8").read()
def rep(a, b, n=1):
    global s
    assert s.count(a) == n, (s.count(a), a[:90])
    s = s.replace(a, b)
rep("| 12 | One syntax error or a 111th character in `klines/<key>.py` and the server does not start; every suite of the Hollow is red for everybody | run the gate before every commit |",
    "| 12 | A slip in one text module hurts everybody (run): a syntax error, or a bad WORDS, PERSONA, PAINS, DONE, LOG or row, and no world starts (`sim/session.py:195`); a bad LINES or THOUGHTS (111 characters, a foreign key) and the game runs, but **every captive in every machine** says a handful of fallback lines (\"Let me go!\"), with one report in the log | run the gate before every commit |")
rep("**quiet** is not used by a factory kind's line rules (give it `None` for a gap).",
    "**quiet**: her eyes do not turn to a rescuer, and in a walking kind she stands still (1874, 1924); it does not silence her (that is `None` for the gap).")
rep("- Forced (an event's `mode, secs`): shown at once,", "- In `despair` and `weep` one line in three is a shared one (`home_longing`, `despair_general`, 1851).\n- Forced (an event's `mode, secs`): shown at once,")
rep("`channel`: `whisper` 1.0, `knock` .3, `trunk` (every device of the kind, whole hive) and others: `social.RATE` (115). Free with an `adjacent`:",
    "`channel` is the rate of what passes: none or `whisper` 1.0, `facing` 2.0, `tap` .5, `knock` .3, `trunk` .5 **and** ties to every other device of the kind in the whole hive (115, 767; run). Free with an `adjacent`:")
rep("the player's \"help\"/\"look\" +.15.", "the player's \"help\"/\"look\" +.15, a strike +.1 for a woman who knows it is one; the lights coming back -.05.")
rep("Outside: her kin search and her town grieves by the kidnapping system; the kind has no part in it.", "Outside: her kin and her town search and grieve by `town_watch.py`; the kind has no part in it.")
rep("| 7 | She faints and the device goes on reading a will of .69 for as long as she is out; the event you sent, and the player's words, are lost (run) |", "| 7 | She faints while refusing and the device goes on reading a will of .69 for as long as she is out; the events you send meanwhile, and the player's words, are lost (run) |")
rep("- Known red before you: `test_hollow_captive_mind.py`'s 30 s mode check. `test_hollow_minds2.py` and `test_hollow_captive_mind.py` with a registered factory mind: being run (their results go here).",
    "- **Not your fault, red as soon as ANY factory row has a `mind`** (run with `demo` registered; reported): `test_hollow_minds2.py:307` \"no factory kind is live yet\", and `test_hollow_captive_mind.py:450-472`, which looks for every mode of every kind in scenes made for v1 (`demo.press`, `demo.whisper` not found) and runs past its time. The kinds' runner `U-M` is the check that counts for yours.")
open(p, "w", encoding="utf-8").write(s)
print(len(s.split("\n")))
