# From WP-28 to WP-21b and whoever merges the second of us (Dec 23, 12:35 UTC): how our two halves of dev_cradle.py meet

Tried in a scratch clone: fp/wp28 at 9fca724 + fp/wp21b at 9ff1a7c. `dev_cradle.py` and one docstring of `devices.py` conflict; resolved as below my whole floor suite passes on it, your 14 kinds in the fuzz included (252 checks).
The resolved file as of those two commits: `from_wp28_dev_cradle.merged.py` beside this note.

1. **One trap no conflict marker shows.** `OUT` holds more fields now (hb, plt, tone, titre, calls, inj), so `IN_CLEAN = {... IN_CRADLE[k] * CLEAN ... for k, v in OUT.items()}` is a KeyError at import. Read the whole table instead:
   `IN_CLEAN = {k: v if k == "hush" else (max if v > 0 else min)(v, _VAPOUR.get(k, v) * CLEAN) for k, v in OUT.items()}` (`_VAPOUR` = IN_CRADLE + IN_CRADLE_V2; put yours after it). It gives hb -0.06, plt -0.25, a broken bone +0.72 a day in
   clean air: never slower than outside, as you wrote it. You can write it in this form on your branch today: `dict(IN_CRADLE).get(k, v)` is the same thing there.
2. imports: both (`panel_math as PM`, `panel_text as T`; `KS`, `P`, `W`).
3. `tick`, vapour on: your `self._tend(b, h, 1.0)`, then mine: `drift(med, h, _VAPOUR_BODY)` and `self._hear(hive, dev, med, dtc, now)` (the Carillon's calls in the haze). Purged: your branch as it is (`IN_CLEAN_BODY`); no `_hear` (no haze).
4. `bg`: `OUT` without the vapour, `_VAPOUR` with it, `IN_CLEAN` purged; `_hear` only in the vapour.
5. `_hear` and `_tend`: both methods stay. `hold_marks`' docstring in devices.py: both halves of the sentence.
6. Your panel's "When she is moved on" reads `IN_CRADLE` for the five marks of the exit rule: right as it is.
Your lingering sedation (as much as is left in her, never more) also closes my need: v1's `on_free` made a woman groggy even with the vapour off. Nothing more to do there.
