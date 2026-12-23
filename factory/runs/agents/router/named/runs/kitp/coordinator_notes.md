# Coordinator notes: KITP The control panels' shared ground (coordinator package; there is NO plan section for it)

## Where you stand
Base `factory-next`. Read first: `runs/kits/coordinator_notes.md` ("Your base", "Rules", "Common": all binding for you too, with your own package name), then `runs/devkit/02_panel.md` (the handbook's panel chapter: read all of it, it is the map of your files), CONTROLS 4.1 and integration 2.2.
The package `kits` (coordinator's machine) is finishing two things in panel.py right now: **one lock per place, an empty place's lock answers "none", and the verb's argument on its way to the economy**. Do not touch those; `git fetch`, look at `fp/kits` before every item, keep your hunks apart from its hunks,
and merge its branch into yours (signed, `--no-ff`) as soon as `runs/kits/READY.md` names them.

## Your brief
Thirty-three machines get their controls from this engine. The handbook's author proved each fault below; the proofs run with `cd <worktree> && PYTHONDONTWRITEBYTECODE=1 python3 -B F/runs/devkit/scratch/panel/proofs.py <name>` (or the script named). First a check that fails, then the fix at the root, then the check stays in the suite.
Small signed commits, most useful first, one line each in `runs/kitp/READY.md` (`<item> <sha> <what a device builder can now rely on>`): the coordinator merges item by item.

1. **An item is lost when an act is undone** (`undone_pack`): what `do_<verb>` took from the player's pack is not given back by `_restore` (panel.py:4255). A player who loses a tool because the monitor undid his act has been robbed.
2. **A refused effect still counts as done** (`eco_refusal`): panel.py:3947 ignores the answer of `apply_effect`: "It is done.", the alarm, the plate used up - and nothing happened. Refused = nothing taken, nothing logged as done, the player told why.
3. **`Done(items=...)` of a verb that is no loot verb vanishes silently** (`items_care`, panel.py:3924): give them, or refuse the table loudly.
4. **Tap and phrase verbs never reach the kind's `do_<verb>`** (`_effect` returns after `ah["tap_ev"]`): when the kind defines one it is called too, under the same throttle, after `tap_ev` is set. No v1 kind changes; several device builders read `tap_ev` in their tick and must not then act twice (say in READY.md how).
5. **A verb whose argument is chosen live** (a flask, a deck, a woman, a town): `ArgSpec.pick(...)`, `num`, `pair`, `food` on a plain button send nothing from the browser. Build a `chips` widget: the server sends `[[value, label, on?], ...]` (at most 12, from the pick's own choices, dimmed when not
   offered), the browser sends the verb with the value; server and browser both (widgets.js, panel_ui.js). Fuzz it: a stale value, another place's value, junk. Readers waiting: bloom (a flask), murmur (a deck), carousel and tally (a woman), lexicon (a town).
6. **Wrong log line when somebody sits down before a fuse ends** (`fuse_drop`, panel.py:4485; the right text `fuse_dropped` exists, panel_text.py:71).
7. **The browser always shows three lock tries** (`tries`; widgets.js:1410, 1693, 1737): the lock's own number.
8. **`vals()` runs once per device verb whose `when` reads a plain name** (`plain_or_dotted`: 7 runs against 0; `Ctx.at` builds a new context each time, panel.py:985): once per snapshot.
9. **`panel.rekey` from a kind's own `work()`** when a new round begins (d6-mimic 4): make it safe, say when it is allowed.
10. **The per-kind command of the plan checks nothing**: `tests/test_hollow_panel.py --kind <key>` prints "all checks passed" having judged only its own stand-ins (design/plan.md:978), `test_hollow_controls_fuzz.py` ignores `--kind`. Bring the handbook's gate (`runs/devkit/demo/panel/gate.py`) into the
    repository as that per-kind mode (live kinds and, with a flag, kinds that are not live yet); the plain run goes over every live kind; keep it under two minutes for one kind.
11. **The suites' stand-in is registered under the key `orrery`** (`shadow.py`; tests/test_hollow_panel.py:470, 915), so the real Haem Orrery is never tested: a `tk_` key. Check the other suites for the same.
12. **A `vals()` that writes state passes unnoticed** (`writing_vals`): the gate compares the device before and after.
13. `panel_math.IN["arbour"]["cage"]` seems clamped to >= .5 (d2-arbour 5): check the whole IN table for triples no player can reach.
14. **Fields nobody reads**: `Dial.effect`, `Verb.take`, `Done.changed`, `Controls.variant`: use them or refuse them in the table check. `info` and `cosmetic` verbs and the design's tabs `hearing` / `board` are refused: write into the interface section of READY.md what a builder uses instead.
15. The docstrings on the `exposure` horizon (devices.py:1435, panel.py:4076, 4094) say a game day, the suite compares a game hour: which is right for the rule that a care verb never lets her last longer? Decide with CONTROLS and decisions.md, then make code, docstring and check agree.

16. **HOT: a healthy woman reads CRITICAL** (found by carousel, lavage, shelfward, lexicon: four machines of four that looked): the panel's LOAD ON HER and the tone of every slot card come from `PM.band("load", ...)` over CONTROLS' load formula, which at the kind's ordinary pace is 0.6 to 1.0 for many kinds, so a rested woman
    in a gentle hour is shown red "at the limit"; and a kind's own reading named `temp`, `hunger`, `thirst` or `energy` is taken for her body's (unless `toll={...}`). The slot card's tone comes from HER (her worst vital against the floor, her strain, her mode), the load gauge says how hard the machine works her on a scale where the
    ordinary pace is the middle; only what really nears the floor is red. Check it with all kinds of the registry: rested woman at the row's default dials = never worse than "steady".
17. **HOT: the engine rewrites the live row** (panel.py:1235-1238 puts the compiled classes and effects - dial, override, ov_open, ov_push - into `kindspec.SPECS[kind]`), so "dump_kindspec.py --out equals dump()" in the registry suite is red as soon as one v2 kind is live: keep the compiled copy beside the row.
18. `arg_for` / the way-out search of the fuzz cannot solve a glyph lock inside a release sequence (d3-shelfward 3), its walker has an empty pack (d1-galvanic 3: `lay` needs a plate): give it what the kind's verbs `need`, and the lock's true answer by the panel's own proof.
19. A timing lock's phase cannot be shown on the machine itself (d6-mimic 8: no server clock in a kind's frame): give the client the lock's phase in real time (`f.rt` or a helper), one line in READY.md.

Files: sentient/hollow/panel.py, panel_text.py, panel_math.py, web/js/hollow/widgets.js, panel_ui.js, tests/test_hollow_panel*.py, tests/test_hollow_controls_fuzz.py, tests/test_hollow_controls_py.py and their .mjs parts; anything else goes to its owner through `runs/kitp/needs.md`.
Every control stays what decisions.md allows: inspect, care, sabotage, release, loot, cosmetic; nothing a player does starts or deepens harm.

## Added 11:00 UTC
20. **HOT: the fuzz's woman often never ticks at all** (d4-thorn): `tests/test_hollow_controls_fuzz.py` `Walker.advance` moves `tick_n` by an even number (2.0 s = 40 ticks) while `Devices.update_held` works on every other tick by `hash(n.id) & 1`; with an odd hash (random per run) nothing happens to her: every proof of that run is empty.
    `PYTHONHASHSEED=0..3 python3 -B tests/test_hollow_controls_fuzz.py --kinds thorn`. Fix, then run every kind again: what was green by chance may be red.
21. A lock with `on="slot"` on an EMPTY place still sends `st: "shut"`, the browser draws a live lock whose verb is refused (yoke, stepmill, drover: 3 of 36 views of the demo): `lock_state` answers None there (a dash).
22. `I-PREFIX`: a release step that is already done (an empty circuit's `ret`: d4-bloom 12) counts as done; a step offered only on some visits (d4-thorn) must be reached by waiting a full session, not 40 s.
23. The finder's and the slot map's dots know no "asleep" and no "unheard / dark" tone (d3-tally 9): two more tones in widgets.js, with words beside them.
24. The review's "no hold-to-confirm verb" is wrong for the Spark Gallery (its chains are held 1.0 s); the place chips read "1 1", "2 2" (somnarium).
- (11:01) Item 21's server half is in factory-next (kits e99c013): the lock widget's value at an empty place, or while its verb's `when` refuses, is `{"st": "none", "why": "...", ...}` (`clue: null` too at an empty place). `widgets.js` (~1720) still reads any unknown `st` as shut: draw a dash with `why`, no live control. Do not touch
  `lock_state` in panel.py any more.

## 11:13 UTC: merged into factory-next: everything up to a05883f (as c2a752f). Excellent work, above all test_hollow_panel_kind.py
- Conflicts were small: `apply_effect` now takes `kits`' picked deck AND gives back your word (panel.py ~4217); the fuzz keeps kitm's F8_PROOF beside your unknown-key check. Merge factory-next before you go on and read those two places.
- After each finished item: push to `wip/kitp` and add the line to `runs/kitp/READY.md`: the watcher looks there.
