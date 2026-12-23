# KITP: text for the shared docs
- CONTROLS 2.10: a lock's spec carries `tries` (its own count); its value may be `st: "none"` with `why`: drawn with the reason and a dead key. `rekey` may be called from a kind's own `work()`, never from a `do_<verb>`.
- CONTROLS 3.2: `ArgSpec.pick / num / pair / keys` and `needs="food"` show their choices as `chips` ([[value, label, on]], twelve at most; up to 64 on keys of the kind's own with `arg=`). `Controls.variant` and `Verb.take` are refused; `Dial.effect` is the line the player reads when a dial has turned.
- CONTROLS 3.2: a kind's table no longer writes into its KindSpec row; read `cls.verbs`, `cls.effects`.
- CONTROLS 6.2: the gauge "Load on her" shows `panel_math.pace`: 0.5 is the kind's ordinary pace, 1 twice that. Tones: Idle, Light, Steady 0; Heavy 1; At the limit 2. Red belongs to her vitals. A place's card is toned by her: 3 only when the vital floor is at work or a vital is past its hard mark; 4 asleep, 5 unheard.
- CONTROLS 4.2 (arbour): the cage's load runs from 0.0 to 1.0.
- plan.md 978: `python3 -B tests/test_hollow_panel_kind.py --kind <kind> [--not-live]` judges one kind's panel; without `--kind` every live kind.
