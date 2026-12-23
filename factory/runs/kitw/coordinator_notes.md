# kitw: "her mind's shared ground" - proven faults in captive_mind.py / kindspec._mind / social.py that all 33 factory kinds stand on
(coordinator, 10:50 UTC. Base: factory-next. Branch fp/kitw. Scripts that show each fault: F/runs/devkit/scratch/mind/repro*.py; the chapter: F/runs/devkit/04_mind.md. CM = sentient/hollow/captive_mind.py; line numbers of 66dabc8.)

**The aim**: a woman's mind never goes silent, never freezes and never repeats itself because of a table entry; everything that happens to her is felt, remembered once, and shown. The owner's words: "SENTIENT MEANS SENTIENT". Small, exact changes; no new subsystem.

**Who else is in these files**: `fp/v1txt` (texts of the v1 kinds in CM and klines: merge it into your branch as soon as `runs/v1txt/builder_report.json` exists, before you touch the same lines), `fp/kits` item U (minds2's "no factory kind is live yet"), `fp/wp31r` (tests/kinds), `fp/wp30` (session wiring), `kitm` (suites' expectations), `kitd` (devices.py, background.py, the rest of kindspec.py: it had the `%` and the names `talk`/`limp` first and gave both to you; look at fp/kitd for a finished commit before you start items 5 and 9).
Do not repeat theirs. Keep hunks small.

## Items (each: reproduce first, repair, a test that fails without the repair)
1. **Unconscious = frozen** (CM:1684-1702, `repro.py` 2): while she is unconscious her will flags stay at their last value (0.69), and events and the player's words sent to her meanwhile are lost. An unconscious woman wills nothing: flags go to 0 at once (every reader of `KS.will` sees it, in and out of the world), and what reached her
   while out is kept as at most one dim memory ("somebody spoke") when she wakes, not lost and not replayed. CM:1652-1655: a kind's own `faint` / `collapse` row is used when it has one (`repro2.py`).
2. **Event names that act whatever the row says** (CM:1530-1549, `repro2.py`): `wake`, `gem`, `pulse`, `band`, `taken_*` do v1 things for any kind. Only the v1 kinds that mean them (table by kind), or only when the kind's row has no entry of that name. Galley and stepmill use `pulse`, carousel `band`.
3. **Thoughts written for event words are never drawn** (CM:1507-1568, `repro3.py`), though test_hollow_lines.py:100,268 demands them: some hundreds of written thoughts of 33 kinds are never seen. Draw them where the event's line is chosen (same rate floors as lines; the thought bubble's own rules).
4. **One bad table silences everybody** (CM:82-98, `repro4.py`): a bad LINES or THOUGHTS table of ONE kind gives every captive in every machine the fallback lines, and a syntax error or another bad table stops the session (`sim/session.py:195`). A faulty kind loses only its own words, loudly (one log line with the kind and the reason),
   everything else runs. The suites still fail loudly for it.
5. **`%` in a memory text** (CM:1552, `repro.py` 3) loses her whole second: format safely, and `kindspec._mind` (944-983) refuses at load (with the kind and the key in the message): a bare `%`, an emotion that life/mind.py EMOTIONS does not know, an unknown gaze, shout or event mode, a mode named `talk` or `limp`, a mode without signs.
   ATTENTION: galley, ignition, mindseye, shelfward have such entries today (their builders are told): a refusal must name them clearly.
6. **"Once" memories come back** (CM:577-587, `repro.py` 6): only 24 once-a-hold flags are kept. Keep what is needed for the kind's own once-rows (bounded by the table's size, not by 24).
7. **Every dream or repeated event stores a copy** (check of the Somnarium: "Every dream stores a memory, always the same one, and the copies push out her real memories for good"): the framework's event memories join an equal one of the same hold (count and last time) instead of adding a copy; her real memories are never pushed out
   by a machine's. Look at every caller that writes memories for held women, also out of the world.
8. **The flinch at a unit's touch** (CM:2213-2215, `repro.py` 7) needs a mode literally named panic, struggle, resist, claustro, terror or break: judge by the mode's class in the row (`mind.class`) or its signs.
9. **A mode named `talk` is re-chosen every second** (CM:1795): the framework's own talking must not be found by a kind's name (item 5 refuses it; make the code safe as well).
10. **Neighbours** (social.py:741-786, `repro.py` 4, `repro5.py`): `row` never pairs one device's own seats out of the world; `trunk` ties every device of the kind in the hive. Two women side by side in one machine know each other in the world and out of it, those who cannot see or hear each other do not. `ambient.event` and `SOC.bond` have
    no caller: call them where the design says (plan 02/03, mind chapter), or take them out and say so.
11. Small: `devices.py:1340` names a `captive_mind.on_event` that does not exist (kitd owns devices.py: tell it in your READY.md, do not edit); CM:2962: the reply to "help" adds 0.2 hope every time: once a conversation, less each time.
12. **Pinnable will flags in tests** are wp31r's.

## Done means
Each item: its repro script no longer shows it; a test in the owning suite (test_hollow_captive_mind.py, test_hollow_minds2.py, test_hollow_registry.py, test_hollow_lines.py) that fails without the repair (prove it); v1's fourteen kinds behave as before (test_hive_v1_pin, devices, captive_mind, minds2 green; where a v1 behaviour changes on purpose, say so in
one line). Time a tick of 40 women before and after (no slower than 3 %). `runs/kitw/READY.md`: one line per finished, committed, tested item (commit, what builders must know). Allowed files: sentient/hollow/captive_mind.py, sentient/hollow/social.py, sentient/hollow/kindspec.py (only `_mind` and its messages), the four suites, docs/hollow-captive-minds.md
and docs/api of these modules.

## Added 11:00 UTC
13. `sentient/hollow/ambient.py:188` lists a sight only when somebody is in the machine, so a fixture (Tally Spindle, Censer, Carillon, Mimic: `slots` 0) is never one: the lines and thoughts written under `sight.<key>` can never be said (found by d3-tally). A machine without places counts as a sight while it is on, with its own memory text
    (never "what it does to the women held in it"). ambient.py joins your allowed files.

## Added 11:03 UTC
14. **A dropped hive's tables are let go**: `ambient._DECKS` and `social._GROUPS` keep every hive ever seen (docs/hollow.md promises the opposite). One `forget(hid=None)` in each module (None = the whole world), idempotent, tested; name them in READY.md: WP-30b calls them from the manager. (`kits` does growth, logistics, economy; `kitd` background.)

## 11:13 UTC: merged into factory-next: everything up to 98841b1 (as be08c17). Thank you
- After each finished item: push to `wip/kitw` and add the line to `runs/kitw/READY.md`: the watcher looks there.
